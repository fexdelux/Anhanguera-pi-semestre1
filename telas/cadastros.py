from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Button, DataTable, Input, Select, Static
from .componentes import TelaBase, Formulario, Confirmacao, estrutura, Footer


class TelaCadastro(TelaBase):
    BINDINGS = [('escape', 'voltar', 'Voltar'), ('f2', 'novo', 'Cadastrar'),
                ('f3', 'consultar', 'Consultar'), ('f4', 'alterar', 'Alterar'),
                ('f8', 'excluir', 'Excluir')]

    def __init__(self, tipo):
        super().__init__()
        self.tipo = tipo
        self.registros = []

    def compose(self) -> ComposeResult:
        yield from estrutura('CADASTROS / ' + self.tipo.upper())
        with Horizontal(classes='filtros'):
            if self.tipo == 'livros':
                yield Select([('Todos', 'todos'), ('Título', 'titulo'), ('Autor', 'autor'),
                              ('Ano', 'ano'), ('Disponíveis', 'disponiveis')],
                             value='todos', allow_blank=False, id='criterio')
            yield Input(placeholder='Busca por nome ou identificação' if self.tipo == 'usuarios'
                        else 'Informe o texto ou ano para pesquisar', id='busca')
            yield Button('Consultar', id='consultar')
        yield Static('Selecione uma linha com as setas para alterar ou excluir.', classes='ajuda')
        yield DataTable(id='tabela', cursor_type='row', zebra_stripes=True)
        yield Static('', id='quantidade')
        with Horizontal(classes='acoes'):
            yield Button('Cadastrar [F2]', id='novo', variant='success')
            yield Button('Alterar [F4]', id='alterar')
            yield Button('Excluir [F8]', id='excluir', variant='error')
            yield Button('Voltar [Esc]', id='voltar')
        yield Footer()

    def on_mount(self):
        tabela = self.query_one(DataTable)
        tabela.add_columns(*(['Identificação', 'Nome', 'Contato'] if self.tipo == 'usuarios'
                            else ['Código', 'Título', 'Autor', 'Ano', 'Disponíveis']))
        self.action_consultar()

    def action_consultar(self):
        def executar():
            busca = self.query_one('#busca', Input).value.strip()
            biblioteca = self.app.biblioteca
            if self.tipo == 'usuarios':
                registros = biblioteca.usuarios(busca)
                linhas = [(u.identificacao, u.nome, u.contato) for u in registros]
            else:
                criterio = self.query_one('#criterio', Select).value
                registros = biblioteca.livros(busca, criterio)
                linhas = [(str(l.codigo), l.titulo, l.autor, str(l.ano), str(l.copias))
                          for l in registros]
            tabela = self.query_one(DataTable)
            tabela.clear()
            tabela.add_rows(linhas)
            self.registros = registros
            self.query_one('#quantidade', Static).update(
                f'{len(registros)} registro(s).' if registros else 'Nenhum registro encontrado.')
        self.tentar(executar)

    def selecionado(self):
        indice = self.query_one(DataTable).cursor_row
        if not self.registros or indice >= len(self.registros):
            self.notify('Consulte e selecione um registro primeiro.', severity='warning')
            return None
        return self.registros[indice]

    def formulario(self, registro=None):
        biblioteca = self.app.biblioteca
        if self.tipo == 'usuarios':
            campos = [('identificacao', 'Identificação (única)', registro.identificacao if registro else '', bool(registro)),
                      ('nome', 'Nome', registro.nome if registro else '', False),
                      ('contato', 'Contato', registro.contato if registro else '', False)]
            def salvar(v):
                biblioteca.salvar_usuario(v['identificacao'], v['nome'], v['contato'], bool(registro))
        else:
            campos = [('titulo', 'Título', registro.titulo if registro else '', False),
                      ('autor', 'Autor', registro.autor if registro else '', False),
                      ('ano', 'Ano de publicação', registro.ano if registro else '', False)]
            if not registro:
                campos.append(('copias', 'Quantidade inicial de cópias', '', False))
            def salvar(v):
                biblioteca.salvar_livro(v['titulo'], v['autor'], v['ano'], v.get('copias'),
                                       registro.codigo if registro else None)
        self.app.push_screen(Formulario(('ALTERAR ' if registro else 'CADASTRAR ') + self.tipo.upper(),
                                         campos, salvar), self.concluido)

    def concluido(self, salvo):
        if salvo:
            self.notify('Registro salvo no PostgreSQL.')
            self.action_consultar()

    def action_novo(self):
        self.formulario()

    def action_alterar(self):
        registro = self.selecionado()
        if registro:
            self.formulario(registro)

    def action_excluir(self):
        registro = self.selecionado()
        if not registro:
            return
        nome = registro.nome if self.tipo == 'usuarios' else registro.titulo
        def confirmar(sim):
            if sim:
                def executar():
                    if self.tipo == 'usuarios':
                        self.app.biblioteca.excluir_usuario(registro.identificacao)
                    else:
                        self.app.biblioteca.excluir_livro(registro.codigo)
                    self.notify('Registro excluído.')
                    self.action_consultar()
                self.tentar(executar)
        self.app.push_screen(Confirmacao(f'Excluir {nome}? Registros com empréstimos no histórico serão preservados.'), confirmar)

    def on_button_pressed(self, evento: Button.Pressed):
        getattr(self, 'action_' + evento.button.id)()

    def on_input_submitted(self, evento: Input.Submitted):
        self.action_consultar()
