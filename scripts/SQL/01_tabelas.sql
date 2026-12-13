-- Estrutura mínima. Cada empréstimo corresponde a uma cópia de um livro.
CREATE TABLE usuarios (
    identificacao VARCHAR(40) PRIMARY KEY CHECK (btrim(identificacao) <> ''),
    nome VARCHAR(120) NOT NULL CHECK (btrim(nome) <> ''),
    contato VARCHAR(120) NOT NULL CHECK (btrim(contato) <> '')
);

CREATE TABLE livros (
    codigo INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    titulo VARCHAR(200) NOT NULL CHECK (btrim(titulo) <> ''),
    autor VARCHAR(120) NOT NULL CHECK (btrim(autor) <> ''),
    ano INTEGER NOT NULL CHECK (ano BETWEEN 1 AND 9999),
    copias INTEGER NOT NULL CHECK (copias >= 0)
);

CREATE TABLE emprestimos (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    usuario_id VARCHAR(40) NOT NULL REFERENCES usuarios(identificacao) ON DELETE RESTRICT,
    livro_codigo INTEGER NOT NULL REFERENCES livros(codigo) ON DELETE RESTRICT,
    ativo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE INDEX emprestimos_usuario ON emprestimos(usuario_id);
CREATE INDEX emprestimos_livro ON emprestimos(livro_codigo);
