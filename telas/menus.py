from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Button, Footer, Header, Label, Static
from .componentes import TelaBase


class MenuPrincipal(TelaBase):
    BINDINGS = [('1', 'cadastros', 'Cadastros'), ('2', 'emprestimos', 'Empréstimos'),
                ('0', 'sair', 'Sair'), ('escape', 'sair', 'Sair')]

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(classes='menu'):
            yield Label('BIBLIOTECA', classes='titulo')
            yield Static('Projeto Integrado Síntese - Dados', classes='subtitulo')
            yield Button('1. Cadastros', id='cadastros', variant='primary')
            yield Button('2. Empréstimos', id='emprestimos', variant='primary')
            yield Button('0. Sair', id='sair')
        yield Footer()

    def action_cadastros(self):
        self.app.push_screen(MenuCadastros())

    def action_emprestimos(self):
        from .emprestimos import TelaEmprestimos
        self.app.push_screen(TelaEmprestimos())

    def action_sair(self):
        self.app.action_sair()

    def on_button_pressed(self, evento: Button.Pressed):
        getattr(self, 'action_' + evento.button.id)()


class MenuCadastros(TelaBase):
    BINDINGS = [('1', 'usuarios', 'Usuários'), ('2', 'livros', 'Livros'),
                ('0', 'voltar', 'Voltar'), ('escape', 'voltar', 'Voltar')]

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(classes='menu'):
            yield Label('CADASTROS', classes='titulo')
            yield Button('1. Usuários', id='usuarios', variant='primary')
            yield Button('2. Livros', id='livros', variant='primary')
            yield Button('0. Voltar', id='voltar')
        yield Footer()

    def action_usuarios(self):
        from .cadastros import TelaCadastro
        self.app.push_screen(TelaCadastro('usuarios'))

    def action_livros(self):
        from .cadastros import TelaCadastro
        self.app.push_screen(TelaCadastro('livros'))

    def on_button_pressed(self, evento: Button.Pressed):
        getattr(self, 'action_' + evento.button.id)()
