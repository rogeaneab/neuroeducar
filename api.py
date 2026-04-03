from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. Configuração do Banco de Dados
# Se der erro de banco de novo, mude 'meubanco.db' para 'bancov3.db' abaixo
db = create_engine("sqlite:///meubanco.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db)
Base = declarative_base()

# 2. Modelo da Tabela no Banco
class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String)
    email = Column(String, unique=True)
    senha = Column(String)
    cargo = Column(String) # Coluna essencial para coordenador/professor

Base.metadata.create_all(bind=db)

# 3. Inicialização do FastAPI
app = FastAPI(title="NeuroEducar - Auth")

# 4. Configuração do CORS (Para integração com Frontend JavaScript)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 5. Modelos de Dados (O que a API espera receber)
class CadastroRequest(BaseModel):
    nome: str
    email: str
    senha: str
    cargo: str

class LoginRequest(BaseModel):
    email: str
    senha: str

# 6. Rota de Cadastro
@app.post("/cadastro")
def cadastrar(request: CadastroRequest):
    session = SessionLocal()
    # Verifica se o e-mail já existe
    usuario_existente = session.query(Usuario).filter(Usuario.email == request.email).first()
    if usuario_existente:
        session.close()
        raise HTTPException(status_code=400, detail="E-mail já cadastrado!")
    
    novo_usuario = Usuario(
        nome=request.nome, 
        email=request.email, 
        senha=request.senha, 
        cargo=request.cargo.lower() # Salva sempre em minúsculo para evitar erro
    )
    session.add(novo_usuario)
    session.commit()
    session.close()
    return {"mensagem": f"{request.cargo.capitalize()} cadastrado com sucesso!"}

# 7. Rota de Login (Integração total)
@app.post("/login")
def login(request: LoginRequest):
    session = SessionLocal()
    usuario = session.query(Usuario).filter(
        Usuario.email == request.email, 
        Usuario.senha == request.senha
    ).first()
    session.close()

    if not usuario:
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")

    # Define para onde o usuário deve ir dependendo do cargo
    redirect = "/dashboard-coordenador" if usuario.cargo == "coordenador" else "/dashboard-professor"

    return {
        "status": "sucesso",
        "usuario": {
            "nome": usuario.nome,
            "cargo": usuario.cargo,
            "redirect_to": redirect
        }
    }