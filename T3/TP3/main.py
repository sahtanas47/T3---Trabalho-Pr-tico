from sqlalchemy import select
import criar_banco
from consultas import mostrar_consultas
from database import Session
from models import Item, Usuario


def pedir_id(texto):
    valor = input(texto)
    return int(valor) if valor.isdigit() else 0


def buscar(session, classe, id):
    linha = session.execute(select(classe).where(classe.id == id)).first()
    return linha[0] if linha else None


def listar_acervo(session):
    print("\n=== Acervo ===")
    for linha in session.execute(select(Item)).all():
        item = linha.Item
        status = "Disponível" if item.disponivel() else f"Emprestado a {item.usuarios[0].nome}"
        print(f"[{item.id}] ({item.prateleira.codigo}) {item.detalhes()} | {status}")


def emprestar(session):
    for linha in session.execute(select(Usuario)).all():
        print(f"  [{linha.Usuario.id}] {linha.Usuario.nome}")
    usuario = buscar(session, Usuario, pedir_id("Id do usuário: "))
    listar_acervo(session)
    item = buscar(session, Item, pedir_id("Id do item: "))

    if usuario is None or item is None:
        print("Usuário ou item não encontrado.")
    elif item.emprestar(usuario):
        session.commit()
        print(f"{usuario.nome} pegou '{item.titulo}'.")
    else:
        print("Esse item já está emprestado!")


def devolver(session):
    listar_acervo(session)
    item = buscar(session, Item, pedir_id("Id do item a devolver: "))

    if item is None or item.disponivel():
        print("Esse item não está emprestado.")
    else:
        usuario = item.usuarios[0]
        item.devolver(usuario)
        session.commit()
        print(f"{usuario.nome} devolveu '{item.titulo}'.")


def main():
    criar_banco.criar_tabelas()
    criar_banco.popular()
    session = Session()

    while True:
        print("\n--- MENU DA BIBLIOTECA ---")
        print("1. Listar acervo")
        print("2. Emprestar item")
        print("3. Devolver item")
        print("4. Mostrar as 3 consultas")
        print("0. Sair")
        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            listar_acervo(session)
        elif opcao == "2":
            emprestar(session)
        elif opcao == "3":
            devolver(session)
        elif opcao == "4":
            mostrar_consultas(session)
        elif opcao == "0":
            print("Saindo do programa...")
            break
        else:
            print("Opção inválida!")

    session.close()


if __name__ == "__main__":
    main()
