"""Componentes compartilhados: confirmação, formulários e mensagens."""
import logging
import psycopg
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen, Screen
from textual.widgets import Button, Footer, Header, Input, Label, Static
from biblioteca import RegraNegocio


def mensagem_erro(erro):
    if isinstance(erro, RegraNegocio):
        return str(erro)
    logging.getLogger(__name__).warning('Falha de acesso ao banco: %s', type(erro).__name__)
    return 'Não foi possível acessar o banco. Confira o Docker e as configurações do .env.'


class TelaBase(Screen):
    BINDINGS = [('escape', 'voltar', 'Voltar')]

    def action_voltar(self):
        self.app.pop_screen()

    def tentar(self, operacao):
        try:
            return operacao()
        except (RegraNegocio, psycopg.Error) as erro:
            self.notify(mensagem_erro(erro), severity='error', timeout=7)
            return None


class Confirmacao(ModalScreen[bool]):
    BINDINGS = [('escape', 'cancelar', 'Cancelar')]

    def __init__(self, mensagem):
        super().__init__()
        self.mensagem = mensagem

    def compose(self) -> ComposeResult:
        with Vertical(id='dialogo'):
            yield Label('CONFIRMAÇÃO', classes='titulo')
            yield Static(self.mensagem, markup=False)
            with Horizontal(classes='acoes'):
                yield Button('Confirmar', id='sim', variant='warning')
                yield Button('Cancelar', id='nao')

    def on_mount(self):
        self.query_one('#nao', Button).focus()

    def on_button_pressed(self, evento: Button.Pressed):
        self.dismiss(evento.button.id == 'sim')

    def action_cancelar(self):
        self.dismiss(False)


class Formulario(ModalScreen[bool]):
    """Os campos são tuplas (nome, rótulo, valor inicial, somente leitura)."""
    BINDINGS = [('escape', 'cancelar', 'Cancelar')]

    def __init__(self, titulo, campos, salvar, resumo=None):
        super().__init__()
        self.titulo, self.campos, self.salvar = titulo, campos, salvar
        self.resumo = resumo

    def compose(self) -> ComposeResult:
        with Vertical(id='formulario'):
            yield Label(self.titulo, classes='titulo')
            with VerticalScroll(id='campos'):
                for nome, rotulo, valor, bloqueado in self.campos:
                    yield Label(rotulo)
                    yield Input(value=str(valor), id=nome, disabled=bloqueado)
            yield Static('', id='erro', markup=False)
            with Horizontal(classes='acoes'):
                yield Button('Salvar', id='salvar', variant='success')
                yield Button('Cancelar', id='cancelar')

    def on_button_pressed(self, evento: Button.Pressed):
        if evento.button.id == 'cancelar':
            self.dismiss(False)
        elif evento.button.id == 'salvar':
            valores = {nome: self.query_one(f'#{nome}', Input).value
                       for nome, _, _, _ in self.campos}
            if self.resumo:
                try:
                    mensagem = self.resumo(valores)
                except (RegraNegocio, psycopg.Error) as erro:
                    self.query_one('#erro', Static).update(mensagem_erro(erro))
                else:
                    self.app.push_screen(Confirmacao(mensagem),
                                         lambda sim: self.gravar(valores) if sim else None)
            else:
                self.gravar(valores)

    def gravar(self, valores):
        try:
            self.salvar(valores)
        except (RegraNegocio, psycopg.Error) as erro:
            self.query_one('#erro', Static).update(mensagem_erro(erro))
        else:
            self.dismiss(True)

    def action_cancelar(self):
        self.dismiss(False)


def estrutura(titulo):
    """Cabeçalho nativo reutilizado pelas telas."""
    yield Header()
    yield Label(titulo, classes='titulo')


__all__ = ['TelaBase', 'Confirmacao', 'Formulario', 'estrutura', 'Footer']
