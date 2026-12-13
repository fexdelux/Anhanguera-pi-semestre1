"""Ponto de entrada: python main.py. Execute o banco antes de iniciar."""
import sys


def main():
    try:
        import psycopg
        from configuracao import Configuracao
        from banco import Banco
        from biblioteca import Biblioteca
        from principal import AplicacaoBiblioteca
    except ImportError:
        print('Instale as dependências: python -m pip install -r requirements.txt')
        return 1
    try:
        banco = Banco(Configuracao.carregar())
        banco.verificar()
    except ValueError as erro:
        print(f'Configuração inválida: {erro}')
        return 1
    except psycopg.Error:
        print('Não foi possível acessar o PostgreSQL ou as tabelas.')
        print('Confira o .env e execute: docker compose up -d --wait')
        return 1
    AplicacaoBiblioteca(Biblioteca(banco)).run()
    return 0


if __name__ == '__main__':
    sys.exit(main())
