import unittest
from concurrent.futures import ThreadPoolExecutor
from biblioteca import RegraNegocio
from tests.apoio import AmbienteTeste


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        self.ambiente = AmbienteTeste()
        self.addCleanup(self.ambiente.limpar)
        self.b = self.ambiente.biblioteca
        self.b.salvar_usuario('U1', 'Leitor Teste', 'teste@example.com')
        self.codigo = self.b.salvar_livro('Livro Teste', 'Autor Teste', 2026, 1)

    def test_cadastros_consultas_alteracao(self):
        self.assertEqual(self.b.usuarios('leitor')[0].identificacao, 'U1')
        for criterio, busca in [('titulo', 'teste'), ('autor', 'AUTOR'), ('ano', '2026'), ('disponiveis', '')]:
            self.assertEqual(len(self.b.livros(busca, criterio)), 1)
        self.b.salvar_usuario('U1', 'Nome alterado', 'novo@example.com', True)
        self.b.salvar_livro('Novo título', 'Outro autor', 2025, codigo=self.codigo)
        self.assertEqual(self.b.usuarios()[0].nome, 'Nome alterado')
        self.assertEqual(self.b.livros()[0].titulo, 'Novo título')
        self.assertEqual(self.b.livros()[0].copias, 1)

    def test_emprestimo_devolucao_historico(self):
        numero = self.b.emprestar('U1', self.codigo)
        self.assertEqual(self.b.livros()[0].copias, 0)
        self.assertEqual(len(self.b.emprestimos(True)), 1)
        with self.assertRaisesRegex(RegraNegocio, 'sem cópias'):
            self.b.emprestar('U1', self.codigo)
        self.b.devolver(numero)
        self.assertEqual(self.b.livros()[0].copias, 1)
        self.assertEqual(self.b.emprestimos(True), [])
        self.assertFalse(self.b.emprestimos()[0].ativo)
        with self.assertRaisesRegex(RegraNegocio, 'já devolvido'):
            self.b.devolver(numero)
        self.assertEqual(self.b.livros()[0].copias, 1)

    def test_exclusao_preserva_historico(self):
        numero = self.b.emprestar('U1', self.codigo)
        for devolvido in [False, True]:
            if devolvido:
                self.b.devolver(numero)
            with self.assertRaisesRegex(RegraNegocio, 'histórico'):
                self.b.excluir_usuario('U1')
            with self.assertRaisesRegex(RegraNegocio, 'histórico'):
                self.b.excluir_livro(self.codigo)

    def test_exclusao_sem_vinculos_nao_repete_codigo(self):
        self.b.excluir_livro(self.codigo)
        novo = self.b.salvar_livro('Novo', 'Autor', 2020, 0)
        self.assertGreater(novo, self.codigo)
        self.b.excluir_usuario('U1')
        self.assertEqual(self.b.usuarios(), [])

    def test_validacao_e_registros_inexistentes(self):
        with self.assertRaisesRegex(RegraNegocio, 'Já existe'):
            self.b.salvar_usuario('U1', 'Outro', 'x')
        for ano, copias in [('abc', 1), (0, 1), (2026, -1), (2026, '1.5')]:
            with self.assertRaises(RegraNegocio):
                self.b.salvar_livro('Título', 'Autor', ano, copias)
        with self.assertRaises(RegraNegocio):
            self.b.salvar_usuario(' ', 'Nome', 'contato')
        with self.assertRaisesRegex(RegraNegocio, 'Usuário não encontrado'):
            self.b.emprestar('INEXISTENTE', self.codigo)
        with self.assertRaisesRegex(RegraNegocio, 'Livro não encontrado'):
            self.b.emprestar('U1', 9999)
        with self.assertRaisesRegex(RegraNegocio, 'não encontrado'):
            self.b.devolver(9999)
        self.assertEqual(self.b.livros()[0].copias, 1)
        self.assertEqual(self.b.emprestimos(), [])

    def test_ultima_copia_com_duas_solicitacoes(self):
        def emprestar(_):
            try:
                return self.b.emprestar('U1', self.codigo)
            except RegraNegocio:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            resultado = list(pool.map(emprestar, range(2)))
        self.assertEqual(sum(r is not None for r in resultado), 1)
        self.assertEqual(self.b.livros()[0].copias, 0)
        self.assertEqual(len(self.b.emprestimos(True)), 1)

    def test_devolucao_concorrente_nao_duplica_estoque(self):
        numero = self.b.emprestar('U1', self.codigo)
        def devolver(_):
            try:
                self.b.devolver(numero)
                return True
            except RegraNegocio:
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            resultado = list(pool.map(devolver, range(2)))
        self.assertEqual(sum(resultado), 1)
        self.assertEqual(self.b.livros()[0].copias, 1)

    def test_rollback_apos_reducao_de_estoque(self):
        # Falha real após UPDATE: o INSERT seguinte deve desfazer a redução.
        with self.ambiente.banco.conectar() as conn:
            conn.execute('ALTER TABLE emprestimos ADD CONSTRAINT bloqueio_teste CHECK (FALSE)')
        import psycopg
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.b.emprestar('U1', self.codigo)
        self.assertEqual(self.b.livros()[0].copias, 1)
        self.assertEqual(self.b.emprestimos(), [])
