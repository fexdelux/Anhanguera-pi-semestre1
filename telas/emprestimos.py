from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Button, DataTable, Static
from .componentes import TelaBase, Formulario, Confirmacao, estrutura, Footer
from biblioteca import RegraNegocio, inteiro


class TelaEmprestimos(TelaBase):
    BINDINGS = [('1', 'novo', 'Emprestar'), ('2', 'devolver', 'Devolver'),
                ('3', 'abertos', 'Em aberto'), ('4', 'historico', 'Histórico'),
                ('0', 'voltar', 'Voltar'), ('escape', 'voltar', 'Voltar')]
    def __init__(self):
        super().__init__()
        self.registros = []
        self.somente_abertos = True

    def compose(self) -> ComposeResult:
        yield from estrutura('EMPRÉSTIMOS')
        yield Static('Cadastre usuário e livro antes de emprestar. Selecione a linha para devolver.', classes='ajuda')
        with Horizontal(classes='acoes'):
            yield Button('1. Registrar empréstimo', id='novo', variant='success')
            yield Button('2. Registrar devolução', id='devolver', variant='warning')
        with Horizontal(classes='acoes'):
            yield Button('3. Em aberto', id='abertos', variant='primary')
            yield Button('4. Histórico', id='historico')
            yield Button('0. Voltar', id='voltar')
        yield DataTable(id='tabela', cursor_type='row', zebra_stripes=True)
        yield Static('', id='quantidade')
        yield Footer()

    def on_mount(self):
        self.query_one(DataTable).add_columns('Empréstimo', 'Identificação', 'Usuário',
                                             'Cód. livro', 'Livro', 'Situação')
        self.atualizar()

    def atualizar(self):
        def executar():
            registros = self.app.biblioteca.emprestimos(self.somente_abertos)
            tabela = self.query_one(DataTable)
            tabela.clear()
            tabela.add_rows([(str(e.id), e.usuario_id, e.nome_usuario, str(e.livro_codigo),
                             e.titulo_livro, 'Em aberto' if e.ativo else 'Devolvido') for e in registros])
            self.registros = registros
            modo = 'Em aberto' if self.somente_abertos else 'Histórico completo'
            self.query_one('#quantidade', Static).update(f'{modo}: {len(registros)} registro(s).')
        self.tentar(executar)

    def action_novo(self):
        def resumo(v):
            codigo = inteiro(v['livro'], 'Código do livro')
            usuario = next((u for u in self.app.biblioteca.usuarios()
                            if u.identificacao == v['usuario'].strip()), None)
            livro = next((l for l in self.app.biblioteca.livros() if l.codigo == codigo), None)
            if not usuario:
                raise RegraNegocio('Usuário não encontrado.')
            if not livro:
                raise RegraNegocio('Livro não encontrado.')
            if livro.copias <= 0:
                raise RegraNegocio('Livro sem cópias disponíveis.')
            return f'Emprestar uma cópia de {livro.titulo} para {usuario.nome} ({usuario.identificacao})?'
        # O serviço revalida tudo na transação: a disponibilidade pode mudar.
        def salvar(v):
            codigo = self.app.biblioteca.emprestar(v['usuario'], v['livro'])
            self.notify(f'Empréstimo {codigo} registrado.')
        self.app.push_screen(Formulario('REGISTRAR EMPRÉSTIMO',
                              [('usuario', 'Identificação do usuário', '', False),
                               ('livro', 'Código do livro', '', False)], salvar, resumo),
                             lambda salvo: self.atualizar() if salvo else None)

    def action_devolver(self):
        indice = self.query_one(DataTable).cursor_row
        if not self.registros or indice >= len(self.registros):
            self.notify('Selecione um empréstimo na tabela.', severity='warning')
            return
        registro = self.registros[indice]
        if not registro.ativo:
            self.notify('Este empréstimo já foi devolvido.', severity='warning')
            return
        def confirmar(sim):
            if sim:
                def executar():
                    self.app.biblioteca.devolver(registro.id)
                    self.notify('Devolução registrada.')
                    self.atualizar()
                self.tentar(executar)
        self.app.push_screen(Confirmacao(f'Devolver empréstimo {registro.id}: '
                                        f'{registro.titulo_livro}, usuário {registro.nome_usuario}?'), confirmar)

    def action_abertos(self):
        self.somente_abertos = True
        self.atualizar()

    def action_historico(self):
        self.somente_abertos = False
        self.atualizar()

    def on_button_pressed(self, evento: Button.Pressed):
        getattr(self, 'action_' + evento.button.id)()
