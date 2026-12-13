import unittest
from textual.widgets import Input, Static
from principal import AplicacaoBiblioteca
from telas.cadastros import TelaCadastro
from telas.componentes import Formulario, Confirmacao
from telas.emprestimos import TelaEmprestimos
from telas.menus import MenuPrincipal, MenuCadastros
from tests.apoio import AmbienteTeste


class TestTelas(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.ambiente = AmbienteTeste()
        self.addCleanup(self.ambiente.limpar)
        self.b = self.ambiente.biblioteca

    async def test_livros_formulario_consulta_alteracao(self):
        from textual.widgets import Select
        app = AplicacaoBiblioteca(self.b)
        async with app.run_test(size=(120, 42)) as piloto:
            await piloto.click('#cadastros')
            await piloto.click('#livros')
            await piloto.click('#novo')
            for campo, valor in [('titulo', 'Livro pelo formulário'), ('autor', 'Autor da tela'),
                                 ('ano', '2026'), ('copias', '2')]:
                app.screen.query_one('#'+campo, Input).value = valor
            await piloto.click('#salvar')
            await piloto.pause()
            self.assertEqual(self.b.livros()[0].copias, 2)
            await piloto.click('#alterar')
            app.screen.query_one('#titulo', Input).value = 'Título corrigido'
            self.assertFalse(app.screen.query('#copias'))
            await piloto.click('#salvar')
            self.assertEqual(self.b.livros()[0].titulo, 'Título corrigido')
            app.screen.query_one('#criterio', Select).value = 'ano'
            app.screen.query_one('#busca', Input).value = '2025'
            await piloto.click('#consultar')
            await piloto.pause()
            self.assertEqual(app.screen.registros, [])
            app.screen.query_one('#busca', Input).value = '2026'
            await piloto.pause(0.4)
            await piloto.click('#consultar')
            self.assertEqual(len(app.screen.registros), 1)

    async def test_navegacao_cadastro_validacao_cancelamento(self):
        app = AplicacaoBiblioteca(self.b)
        async with app.run_test(size=(120, 42)) as piloto:
            await piloto.click('#cadastros')
            await piloto.click('#usuarios')
            self.assertIsInstance(app.screen, TelaCadastro)
            await piloto.click('#novo')
            await piloto.click('#salvar')
            self.assertIsInstance(app.screen, Formulario)
            self.assertIn('Identificação', str(app.screen.query_one('#erro', Static).render()))
            for campo, valor in [('identificacao', 'TELA1'), ('nome', 'Leitor da Tela'), ('contato', 'tela@example.com')]:
                app.screen.query_one('#'+campo, Input).value = valor
            # Aguardar a proteção contra cliques repetidos do botão Textual.
            await piloto.pause(0.4)
            await piloto.click('#salvar')
            await piloto.pause()
            self.assertEqual(self.b.usuarios()[0].nome, 'Leitor da Tela')
            await piloto.click('#alterar')
            app.screen.query_one('#nome', Input).value = 'Nome corrigido'
            await piloto.click('#salvar')
            self.assertEqual(self.b.usuarios()[0].nome, 'Nome corrigido')
            await piloto.click('#novo')
            await piloto.press('escape')
            self.assertEqual(len(self.b.usuarios()), 1)
            await piloto.click('#excluir')
            await piloto.click('#nao')
            self.assertEqual(len(self.b.usuarios()), 1)
            await piloto.click('#excluir')
            await piloto.click('#sim')
            self.assertEqual(self.b.usuarios(), [])
            await piloto.press('escape')
            self.assertIsInstance(app.screen, MenuCadastros)
            await piloto.press('escape')
            self.assertIsInstance(app.screen, MenuPrincipal)
            await piloto.press('escape')
            self.assertIsInstance(app.screen, Confirmacao)
            await piloto.click('#nao')
            self.assertIsInstance(app.screen, MenuPrincipal)

    async def test_emprestimo_devolucao_e_historico(self):
        self.b.salvar_usuario('T1', 'Usuário da tela', 'teste')
        codigo = self.b.salvar_livro('Livro da tela', 'Autor', 2026, 1)
        app = AplicacaoBiblioteca(self.b)
        async with app.run_test(size=(120, 42)) as piloto:
            await piloto.click('#emprestimos')
            self.assertIsInstance(app.screen, TelaEmprestimos)
            await piloto.click('#novo')
            app.screen.query_one('#usuario', Input).value = 'T1'
            app.screen.query_one('#livro', Input).value = str(codigo)
            await piloto.click('#salvar')
            self.assertIsInstance(app.screen, Confirmacao)
            await piloto.click('#sim')
            await piloto.pause()
            self.assertEqual(len(app.screen.registros), 1)
            await piloto.click('#devolver')
            await piloto.click('#sim')
            await piloto.pause()
            self.assertEqual(app.screen.registros, [])
            await piloto.click('#historico')
            self.assertEqual(len(app.screen.registros), 1)
            self.assertFalse(app.screen.registros[0].ativo)
            self.assertEqual(self.b.livros()[0].copias, 1)
