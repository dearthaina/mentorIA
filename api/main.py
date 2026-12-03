"""
API do MentorIA.

Executar a partir da RAIZ do projeto:
    uvicorn api.main:app --reload

Todas as rotas (exceto GET / e GET /health) exigem o access token do Supabase
no cabeçalho Authorization: Bearer <token>.

O CRUD antigo, sem autenticação, foi movido para api/crud_legado.py
e NÃO é registrado aqui.
"""

import os

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from pypdf.errors import PyPdfError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.sql import func
from storage3.exceptions import StorageException

from api.auth import (
    UsuarioAutenticado,
    buscar_usuario_cadastrado,
    obter_usuario_atual,
    obter_usuario_autenticado
)
from api.database import get_db
from api.models import Conversa, ConversaDocumento, Mensagem, Usuario
from api.schemas import (
    CadastroEntrada,
    ConversaSaida,
    DocumentoSaida,
    FonteSaida,
    MensagemSaida,
    PerguntaEntrada,
    RespostaSaida,
    SessaoSaida,
    UsuarioSaida
)
from api.services.busca_semantica_service import (
    QUANTIDADE_TRECHOS,
    buscar_trechos_da_conversa
)
from api.services.conversa_service import (
    MAXIMO_ARQUIVOS,
    TAMANHO_MAXIMO_BYTES,
    ArquivoInvalido,
    criar_conversa_com_documentos,
    normalizar_nome_arquivo,
    validar_pdf
)
from api.services.embedding_service import ErroEmbedding, gerar_embedding_pergunta
from api.services.llm_service import MAX_HISTORICO, ErroLLM, gerar_resposta

app = FastAPI(title="MentorIA API")

# Endereços do frontend separados por vírgula, ex.:
# FRONTEND_ORIGIN=https://mentoria.vercel.app,http://localhost:4200
# A barra final é removida, porque o navegador envia a origem sem ela.
ORIGENS_FRONTEND = [
    origem.strip().rstrip("/")
    for origem in os.getenv("FRONTEND_ORIGIN", "http://localhost:4200").split(",")
    if origem.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGENS_FRONTEND,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# =========================
# AUXILIARES
# =========================

def _erro_http(erro: Exception) -> HTTPException:
    """Converte falhas conhecidas dos serviços em respostas HTTP claras."""
    if isinstance(erro, ArquivoInvalido):
        return HTTPException(status_code=erro.status_code, detail=str(erro))

    if isinstance(erro, PyPdfError):
        return HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Não foi possível ler o PDF. Ele pode estar corrompido ou protegido por senha."
        )

    if isinstance(erro, (ErroEmbedding, ErroLLM)):
        return HTTPException(
            status_code=(
                status.HTTP_429_TOO_MANY_REQUESTS
                if erro.limite_atingido
                else status.HTTP_503_SERVICE_UNAVAILABLE
            ),
            detail=str(erro)
        )

    if isinstance(erro, StorageException):
        return HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Não foi possível acessar o armazenamento de arquivos. Tente novamente."
        )

    if isinstance(erro, ValueError):
        # Ex.: "Não foi possível extrair texto deste PDF."
        return HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(erro)
        )

    raise erro


def _buscar_conversa_do_usuario(
    db: Session,
    id_conversa: int,
    usuario: Usuario
) -> Conversa:
    conversa = (
        db.query(Conversa)
        .options(
            selectinload(Conversa.documentos_associacoes)
            .selectinload(ConversaDocumento.documento)
        )
        .filter(
            Conversa.id_conversa == id_conversa,
            Conversa.id_usuario == usuario.id_usuario
        )
        .first()
    )

    # 404 também para conversas de outro usuário: não revela que existem
    if conversa is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversa não encontrada."
        )

    return conversa


CONTEXTO_RESPOSTA_ANTERIOR = 400


def _buscar_trechos_com_contexto(
    db: Session,
    id_conversa: int,
    pergunta: str,
    historico: list[dict]
) -> list[dict]:
    """
    Perguntas de acompanhamento ("explique o primeiro deles") não dizem
    o assunto. Por isso, além da busca pela pergunta atual, fazemos uma
    segunda busca com a troca anterior (pergunta + início da resposta)
    junto da pergunta atual, e unimos os resultados.
    """
    trechos = buscar_trechos_da_conversa(
        db, id_conversa, gerar_embedding_pergunta(pergunta)
    )

    ultima_pergunta = next(
        (m["conteudo"] for m in reversed(historico) if m["origem"] == "usuario"),
        None
    )

    if not ultima_pergunta:
        return trechos

    ultima_resposta = next(
        (m["conteudo"] for m in reversed(historico) if m["origem"] == "ia"),
        ""
    )
    consulta_contextual = (
        f"{ultima_pergunta}\n"
        f"{ultima_resposta[:CONTEXTO_RESPOSTA_ANTERIOR]}\n"
        f"{pergunta}"
    )
    trechos_contexto = buscar_trechos_da_conversa(
        db, id_conversa, gerar_embedding_pergunta(consulta_contextual)
    )

    # Une as duas buscas, sem repetir trechos, mantendo a maior similaridade
    unidos: dict[tuple, dict] = {}

    for trecho in trechos + trechos_contexto:
        chave = trecho["id_chunk"]

        if chave not in unidos or trecho["similaridade"] > unidos[chave]["similaridade"]:
            unidos[chave] = trecho

    return sorted(
        unidos.values(),
        key=lambda trecho: trecho["similaridade"],
        reverse=True
    )[:QUANTIDADE_TRECHOS]


def _conversa_saida(conversa: Conversa) -> ConversaSaida:
    return ConversaSaida(
        id_conversa=conversa.id_conversa,
        titulo=conversa.titulo,
        data_criacao=conversa.data_criacao,
        data_atualizacao=conversa.data_atualizacao,
        documentos=[
            DocumentoSaida.model_validate(associacao.documento)
            for associacao in conversa.documentos_associacoes
        ]
    )


# =========================
# SAÚDE
# =========================

@app.get("/")
def raiz():
    return {"mensagem": "API MentorIA funcionando!"}


@app.get("/health")
def health():
    """Verificação do Render: sem login e sem acessar o banco."""
    return {"status": "ok"}


# =========================
# SESSÃO E CADASTRO
# =========================

@app.get("/me", response_model=SessaoSaida)
def sessao_atual(
    autenticado: UsuarioAutenticado = Depends(obter_usuario_autenticado),
    db: Session = Depends(get_db)
):
    usuario = buscar_usuario_cadastrado(db, autenticado)

    return SessaoSaida(
        cadastrado=usuario is not None,
        email=autenticado.email,
        nome=usuario.nome if usuario else autenticado.nome,
        usuario=UsuarioSaida.model_validate(usuario) if usuario else None
    )


@app.post(
    "/me/cadastro",
    response_model=UsuarioSaida,
    status_code=status.HTTP_201_CREATED
)
def concluir_cadastro(
    dados: CadastroEntrada,
    autenticado: UsuarioAutenticado = Depends(obter_usuario_autenticado),
    db: Session = Depends(get_db)
):
    if buscar_usuario_cadastrado(db, autenticado) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cadastro já concluído."
        )

    if db.query(Usuario).filter(Usuario.ra == dados.ra).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este RA já está cadastrado."
        )

    usuario = Usuario(
        ra=dados.ra,
        nome=dados.nome or autenticado.nome,
        email=autenticado.email,
        auth_uid=autenticado.auth_uid,
        senha_hash=None
    )

    try:
        db.add(usuario)
        db.commit()
    except IntegrityError:
        # Corrida entre duas requisições com o mesmo RA ou e-mail
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="RA ou e-mail já cadastrado."
        )

    db.refresh(usuario)

    return usuario


# =========================
# CONVERSAS
# =========================

@app.post(
    "/conversas",
    response_model=ConversaSaida,
    status_code=status.HTTP_201_CREATED
)
def criar_conversa(
    arquivos: list[UploadFile] = File(...),
    titulo: str | None = Form(default=None, max_length=150),
    usuario: Usuario = Depends(obter_usuario_atual),
    db: Session = Depends(get_db)
):
    if not arquivos:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Envie pelo menos um PDF."
        )

    if len(arquivos) > MAXIMO_ARQUIVOS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Envie no máximo {MAXIMO_ARQUIVOS} PDFs por conversa."
        )

    recebidos = []

    try:
        # Valida todos os arquivos antes de enviar qualquer um ao Storage
        for arquivo in arquivos:
            nome = normalizar_nome_arquivo(arquivo.filename)
            # Lê no máximo 1 byte além do limite, para detectar excesso
            conteudo = arquivo.file.read(TAMANHO_MAXIMO_BYTES + 1)

            validar_pdf(nome, conteudo)
            recebidos.append((nome, conteudo))

        conversa = criar_conversa_com_documentos(
            db=db,
            id_usuario=usuario.id_usuario,
            arquivos=recebidos,
            titulo=titulo
        )

    except Exception as erro:
        raise _erro_http(erro) from erro

    return _conversa_saida(
        _buscar_conversa_do_usuario(db, conversa.id_conversa, usuario)
    )


@app.get("/conversas", response_model=list[ConversaSaida])
def listar_conversas(
    usuario: Usuario = Depends(obter_usuario_atual),
    db: Session = Depends(get_db)
):
    conversas = (
        db.query(Conversa)
        .options(
            selectinload(Conversa.documentos_associacoes)
            .selectinload(ConversaDocumento.documento)
        )
        .filter(Conversa.id_usuario == usuario.id_usuario)
        .order_by(Conversa.data_atualizacao.desc(), Conversa.id_conversa.desc())
        .all()
    )

    return [_conversa_saida(conversa) for conversa in conversas]


@app.get("/conversas/{id_conversa}", response_model=ConversaSaida)
def buscar_conversa(
    id_conversa: int,
    usuario: Usuario = Depends(obter_usuario_atual),
    db: Session = Depends(get_db)
):
    return _conversa_saida(
        _buscar_conversa_do_usuario(db, id_conversa, usuario)
    )


@app.get(
    "/conversas/{id_conversa}/mensagens",
    response_model=list[MensagemSaida]
)
def listar_mensagens(
    id_conversa: int,
    usuario: Usuario = Depends(obter_usuario_atual),
    db: Session = Depends(get_db)
):
    _buscar_conversa_do_usuario(db, id_conversa, usuario)

    return (
        db.query(Mensagem)
        .filter(Mensagem.id_conversa == id_conversa)
        .order_by(Mensagem.id_mensagem)
        .all()
    )


@app.post(
    "/conversas/{id_conversa}/perguntas",
    response_model=RespostaSaida,
    status_code=status.HTTP_201_CREATED
)
def perguntar(
    id_conversa: int,
    dados: PerguntaEntrada,
    usuario: Usuario = Depends(obter_usuario_atual),
    db: Session = Depends(get_db)
):
    conversa = _buscar_conversa_do_usuario(db, id_conversa, usuario)

    # Últimas mensagens, em ordem cronológica, para perguntas de acompanhamento
    anteriores = (
        db.query(Mensagem)
        .filter(Mensagem.id_conversa == id_conversa)
        .order_by(Mensagem.id_mensagem.desc())
        .limit(MAX_HISTORICO)
        .all()
    )
    historico = [
        {"origem": mensagem.origem, "conteudo": mensagem.conteudo}
        for mensagem in reversed(anteriores)
    ]

    try:
        trechos = _buscar_trechos_com_contexto(
            db, id_conversa, dados.pergunta, historico
        )
        texto_resposta = gerar_resposta(dados.pergunta, trechos, historico)

    except Exception as erro:
        raise _erro_http(erro) from erro

    # Pergunta e resposta só são gravadas juntas, depois que a IA respondeu
    mensagem_usuario = Mensagem(
        id_conversa=id_conversa,
        origem="usuario",
        conteudo=dados.pergunta
    )
    mensagem_ia = Mensagem(
        id_conversa=id_conversa,
        origem="ia",
        conteudo=texto_resposta
    )

    db.add(mensagem_usuario)
    db.flush()
    db.add(mensagem_ia)
    conversa.data_atualizacao = func.now()
    db.commit()

    db.refresh(mensagem_usuario)
    db.refresh(mensagem_ia)

    return RespostaSaida(
        pergunta=MensagemSaida.model_validate(mensagem_usuario),
        resposta=MensagemSaida.model_validate(mensagem_ia),
        fontes=[
            FonteSaida(
                id_documento=trecho["id_documento"],
                documento=trecho["documento"],
                pagina=trecho["pagina"],
                similaridade=round(trecho["similaridade"], 4)
            )
            for trecho in trechos
        ]
    )
