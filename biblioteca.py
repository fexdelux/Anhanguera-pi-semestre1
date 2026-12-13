"""Regras da biblioteca, independentes das telas do Textual.

SQL parametrizado protege os valores. As alterações de circulação são atômicas.
"""
from psycopg.errors import ForeignKeyViolation, UniqueViolation
from banco import Banco
from entidades import Livro, Usuario, Emprestimo


class RegraNegocio(ValueError):
    """Problema de entrada ou operação que pode ser explicado ao usuário."""


def texto(valor, campo, limite):
    valor = str(valor).strip()
    if not valor or len(valor) > limite:
        raise RegraNegocio(f'{campo}: informe de 1 a {limite} caracteres.')
    return valor


def inteiro(valor, campo, minimo=1, maximo=2147483647):
    try:
        if isinstance(valor, bool):
            raise ValueError
        resultado = int(str(valor).strip())
    except (ValueError, TypeError):
        raise RegraNegocio(f'{campo}: informe um número inteiro.') from None
    if not minimo <= resultado <= maximo:
        raise RegraNegocio(f'{campo}: valor permitido de {minimo} a {maximo}.')
    return resultado


class Biblioteca:
    def __init__(self, banco: Banco):
        self.banco = banco

    def usuarios(self, busca=''):
        with self.banco.conectar() as conn:
            rows = conn.execute('SELECT identificacao, nome, contato FROM usuarios '
                                'WHERE strpos(lower(nome), lower(%s)) > 0 '
                                'OR strpos(lower(identificacao), lower(%s)) > 0 '
                                'ORDER BY nome, identificacao', (busca, busca)).fetchall()
        return [Usuario(*r) for r in rows]

    def salvar_usuario(self, identificacao, nome, contato, alterar=False):
        identificacao = texto(identificacao, 'Identificação', 40)
        nome = texto(nome, 'Nome', 120)
        contato = texto(contato, 'Contato', 120)
        try:
            with self.banco.conectar() as conn:
                if alterar:
                    cur = conn.execute('UPDATE usuarios SET nome=%s, contato=%s '
                                       'WHERE identificacao=%s RETURNING identificacao',
                                       (nome, contato, identificacao))
                    if not cur.fetchone():
                        raise RegraNegocio('Usuário não encontrado. Atualize a consulta.')
                else:
                    conn.execute('INSERT INTO usuarios VALUES (%s,%s,%s)',
                                 (identificacao, nome, contato))
        except UniqueViolation:
            raise RegraNegocio('Já existe um usuário com essa identificação.') from None

    def excluir_usuario(self, identificacao):
        try:
            with self.banco.conectar() as conn:
                if not conn.execute('DELETE FROM usuarios WHERE identificacao=%s RETURNING identificacao',
                                    (identificacao,)).fetchone():
                    raise RegraNegocio('Usuário não encontrado.')
        except ForeignKeyViolation:
            raise RegraNegocio('Usuário possui empréstimos no histórico e não pode ser excluído.') from None

    def livros(self, busca='', criterio='todos'):
        filtros = {
            'todos': ('TRUE', ()),
            'titulo': ('strpos(lower(titulo), lower(%s)) > 0', (busca,)),
            'autor': ('strpos(lower(autor), lower(%s)) > 0', (busca,)),
            'ano': ('ano = %s', (inteiro(busca, 'Ano', maximo=9999),) if criterio == 'ano' else ()),
            'disponiveis': ('copias > 0', ()),
        }
        if criterio not in filtros:
            raise RegraNegocio('Critério de consulta inválido.')
        filtro, valores = filtros[criterio]
        with self.banco.conectar() as conn:
            rows = conn.execute('SELECT codigo,titulo,autor,ano,copias FROM livros WHERE '
                                + filtro + ' ORDER BY codigo', valores).fetchall()
        return [Livro(*r) for r in rows]

    def salvar_livro(self, titulo, autor, ano, copias=None, codigo=None):
        titulo = texto(titulo, 'Título', 200)
        autor = texto(autor, 'Autor', 120)
        ano = inteiro(ano, 'Ano', maximo=9999)
        with self.banco.conectar() as conn:
            if codigo is None:
                copias = inteiro(copias, 'Cópias', minimo=0)
                return conn.execute('INSERT INTO livros(titulo,autor,ano,copias) '
                                    'VALUES (%s,%s,%s,%s) RETURNING codigo',
                                    (titulo, autor, ano, copias)).fetchone()[0]
            codigo = inteiro(codigo, 'Código')
            if not conn.execute('UPDATE livros SET titulo=%s,autor=%s,ano=%s '
                                'WHERE codigo=%s RETURNING codigo',
                                (titulo, autor, ano, codigo)).fetchone():
                raise RegraNegocio('Livro não encontrado. Atualize a consulta.')
            return codigo

    def excluir_livro(self, codigo):
        try:
            with self.banco.conectar() as conn:
                if not conn.execute('DELETE FROM livros WHERE codigo=%s RETURNING codigo',
                                    (inteiro(codigo, 'Código'),)).fetchone():
                    raise RegraNegocio('Livro não encontrado.')
        except ForeignKeyViolation:
            raise RegraNegocio('Livro possui empréstimos no histórico e não pode ser excluído.') from None

    def emprestar(self, usuario_id, codigo):
        usuario_id = texto(usuario_id, 'Identificação', 40)
        codigo = inteiro(codigo, 'Código do livro')
        with self.banco.conectar() as conn:
            # O bloqueio mantém o usuário existente durante a operação.
            if not conn.execute('SELECT identificacao FROM usuarios WHERE identificacao=%s FOR KEY SHARE',
                                (usuario_id,)).fetchone():
                raise RegraNegocio('Usuário não encontrado.')
            # UPDATE condicional serializa empréstimos concorrentes da última cópia.
            if not conn.execute('UPDATE livros SET copias=copias-1 '
                                'WHERE codigo=%s AND copias>0 RETURNING codigo', (codigo,)).fetchone():
                existe = conn.execute('SELECT codigo FROM livros WHERE codigo=%s', (codigo,)).fetchone()
                raise RegraNegocio('Livro sem cópias disponíveis.' if existe else 'Livro não encontrado.')
            return conn.execute('INSERT INTO emprestimos(usuario_id,livro_codigo) '
                                'VALUES (%s,%s) RETURNING id', (usuario_id, codigo)).fetchone()[0]

    def devolver(self, identificador):
        identificador = inteiro(identificador, 'Número do empréstimo')
        with self.banco.conectar() as conn:
            registro = conn.execute('UPDATE emprestimos SET ativo=FALSE '
                                    'WHERE id=%s AND ativo=TRUE RETURNING livro_codigo',
                                    (identificador,)).fetchone()
            if not registro:
                existe = conn.execute('SELECT id FROM emprestimos WHERE id=%s', (identificador,)).fetchone()
                raise RegraNegocio('Empréstimo já devolvido.' if existe else 'Empréstimo não encontrado.')
            conn.execute('UPDATE livros SET copias=copias+1 WHERE codigo=%s', (registro[0],))

    def emprestimos(self, somente_abertos=False):
        with self.banco.conectar() as conn:
            rows = conn.execute('SELECT e.id,e.usuario_id,e.livro_codigo,e.ativo,u.nome,l.titulo '
                                'FROM emprestimos e JOIN usuarios u ON u.identificacao=e.usuario_id '
                                'JOIN livros l ON l.codigo=e.livro_codigo '
                                'WHERE (%s=FALSE OR e.ativo=TRUE) ORDER BY e.id',
                                (somente_abertos,)).fetchall()
        return [Emprestimo(*r) for r in rows]
