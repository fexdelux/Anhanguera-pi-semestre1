from dataclasses import dataclass


@dataclass(frozen=True)
class Usuario:
    identificacao: str
    nome: str
    contato: str
