"""Conexões curtas: confirmar ao sair normalmente e desfazer em caso de erro."""
import re
import psycopg
from configuracao import Configuracao


class Banco:
    def __init__(self, configuracao: Configuracao, esquema: str = 'public'):
        if not re.fullmatch(r'[a-z_][a-z0-9_]*', esquema):
            raise ValueError('Nome de esquema inválido.')
        self.configuracao = configuracao
        self.esquema = esquema

    def conectar(self):
        c = self.configuracao
        return psycopg.connect(host=c.host, port=c.porta, dbname=c.banco,
                               user=c.usuario, password=c.senha, connect_timeout=3,
                               options=f'-c search_path={self.esquema} -c statement_timeout=5000')

    def verificar(self):
        with self.conectar() as conn:
            conn.execute('SELECT identificacao FROM usuarios LIMIT 1')
            conn.execute('SELECT codigo FROM livros LIMIT 1')
            conn.execute('SELECT id FROM emprestimos LIMIT 1')
