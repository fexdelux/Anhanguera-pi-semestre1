from dataclasses import dataclass


@dataclass(frozen=True)
class Livro:
    codigo: int
    titulo: str
    autor: str
    ano: int
    copias: int
