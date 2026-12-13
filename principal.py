from textual.app import App
from biblioteca import Biblioteca
from telas.menus import MenuPrincipal
from telas.componentes import Confirmacao


class AplicacaoBiblioteca(App):
    TITLE = 'Biblioteca acadêmica'
    SUB_TITLE = 'Anhanguera • Ciência de Dados'
    CSS_PATH = 'telas/estilo.tcss'
    BINDINGS = [('ctrl+q', 'sair', 'Sair')]

    def __init__(self, biblioteca: Biblioteca):
        super().__init__()
        self.biblioteca = biblioteca

    def on_mount(self):
        self.push_screen(MenuPrincipal())

    def action_sair(self):
        self.push_screen(Confirmacao('Encerrar a aplicação? Os dados salvos permanecem no PostgreSQL.'),
                         lambda sim: self.exit() if sim else None)
