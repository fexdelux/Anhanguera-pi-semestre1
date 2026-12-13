from pathlib import Path
from uuid import uuid4
from psycopg import sql
from banco import Banco
from configuracao import Configuracao
from biblioteca import Biblioteca


class AmbienteTeste:
    """Cria e remove somente um esquema exclusivo, sem tocar no acervo público."""
    def __init__(self):
        self.nome = 'teste_' + uuid4().hex
        self.base = Banco(Configuracao.carregar())
        with self.base.conectar() as conn:
            conn.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(self.nome)))
        self.banco = Banco(self.base.configuracao, self.nome)
        with self.banco.conectar() as conn:
            conn.execute((Path(__file__).parents[1] / 'scripts/SQL/01_tabelas.sql').read_text(encoding='utf-8'))
        self.biblioteca = Biblioteca(self.banco)

    def limpar(self):
        with self.base.conectar() as conn:
            conn.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(self.nome)))
