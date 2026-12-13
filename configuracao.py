"""Leitura simples de chave=valor usando somente a biblioteca padrão."""
import os
from dataclasses import dataclass
from pathlib import Path

PASTA = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Configuracao:
    host: str
    porta: int
    banco: str
    usuario: str
    senha: str

    @classmethod
    def carregar(cls, caminho: Path = PASTA / '.env'):
        valores = {}
        if caminho.exists():
            for numero, linha in enumerate(caminho.read_text(encoding='utf-8-sig').splitlines(), 1):
                linha = linha.strip()
                if not linha or linha.startswith('#'):
                    continue
                chave, separador, valor = linha.partition('=')
                if not separador:
                    raise ValueError(f'Linha {numero} inválida no .env. Use CHAVE=valor.')
                valores[chave.strip()] = valor.strip().strip('"\'')
        chaves = ['POSTGRES_HOST', 'POSTGRES_PORT', 'POSTGRES_DB',
                  'POSTGRES_USER', 'POSTGRES_PASSWORD']
        for chave in chaves:
            valores[chave] = os.environ.get(chave, valores.get(chave, ''))
            if not valores[chave]:
                raise ValueError(f'Defina {chave} no .env. Consulte .env.example.')
        try:
            porta = int(valores['POSTGRES_PORT'])
        except ValueError:
            raise ValueError('POSTGRES_PORT deve ser um número inteiro.') from None
        if not 1 <= porta <= 65535:
            raise ValueError('POSTGRES_PORT deve estar entre 1 e 65535.')
        return cls(valores['POSTGRES_HOST'], porta, valores['POSTGRES_DB'],
                   valores['POSTGRES_USER'], valores['POSTGRES_PASSWORD'])
