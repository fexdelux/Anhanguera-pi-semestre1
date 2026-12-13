from dataclasses import dataclass


@dataclass(frozen=True)
class Emprestimo:
    id: int
    usuario_id: str
    livro_codigo: int
    ativo: bool
    nome_usuario: str
    titulo_livro: str
