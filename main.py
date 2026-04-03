from sqlalchemy import create_engine, String, Column, Integer, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. CONFIGURAÇÃO DO BANCO DE DADOS
db = create_engine("sqlite:///meubanco.db")
Session = sessionmaker(bind=db)
session = Session()
Base = declarative_base()

# 2. DEFINIÇÃO DAS TABELAS (MODELS)
class Usuario(Base):
    __tablename__ = 'usuarios'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String)
    email = Column(String)
    senha = Column(String)

    def __init__(self, nome, email, senha):
        self.nome = nome
        self.email = email
        self.senha = senha

class Assistido(Base):
    __tablename__ = 'assistidos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String)
    canal = Column(Integer, ForeignKey("usuarios.id"))

    def __init__(self, titulo, canal): 
        self.titulo = titulo
        self.canal = canal

# CRIA AS TABELAS NO ARQUIVO .DB
Base.metadata.create_all(bind=db)

# 3. FUNÇÕES DO SISTEMA (LÓGICA)

def cadastrar_usuario_teste():
    """Verifica se o Miguel já existe, se não, cadastra ele e um vídeo."""
    check = session.query(Usuario).filter_by(email="qlqcoisa@gmail.com").first()
    if not check:
        novo_usuario = Usuario(nome="Miguel", email="qlqcoisa@gmail.com", senha="12052005")
        session.add(novo_usuario)
        session.commit()
        
        novo_video = Assistido(titulo="Aula de SQLAlchemy", canal=novo_usuario.id)
        session.add(novo_video)
        session.commit()
        print("✅ Usuário de teste (Miguel) criado com sucesso!")

def autenticar_usuario():
    print("\n" + "="*30)
    print("      TELA DE LOGIN")
    print("="*30)
    
    email_digitado = input("Digite seu e-mail: ")
    senha_digitada = input("Digite sua senha: ")

    # Busca o usuário pelo e-mail
    usuario = session.query(Usuario).filter_by(email=email_digitado).first()

    if usuario:
        if usuario.senha == senha_digitada:
            print(f"\n✅ ACESSO CONCEDIDO!")
            print(f"Bem-vindo(a), {usuario.nome} (ID: {usuario.id})")
            return usuario
        else:
            print("\n❌ SENHA INCORRETA!")
    else:
        print("\n❌ E-MAIL NÃO ENCONTRADO!")
    
    return None

def listar_videos_do_usuario(usuario):
    print(f"\n--- VÍDEOS ASSISTIDOS POR {usuario.nome.upper()} ---")
    videos = session.query(Assistido).filter_by(canal=usuario.id).all()
    
    if videos:
        for v in videos:
            print(f"🎬 ID: {v.id} | Título: {v.titulo}")
    else:
        print("Nenhum vídeo encontrado para este usuário.")

# 4. EXECUÇÃO PRINCIPAL
if __name__ == "__main__":
    # Garante que temos dados para testar
    cadastrar_usuario_teste()

    while True:
        print("\n--- MENU PRINCIPAL ---")
        print("1. Fazer Login")
        print("2. Sair")
        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            user = autenticar_usuario()
            if user:
                listar_videos_do_usuario(user)
                # Aqui você poderia adicionar mais opções como 'Adicionar Vídeo', etc.
                break # Para o exemplo, vamos encerrar após o login de sucesso
        elif opcao == "2":
            print("Encerrando sistema...")
            break
        else:
            print("Opção inválida, tente novamente.")