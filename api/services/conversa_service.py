"""
Criação de conversas a partir de PDFs enviados pelo aluno.

Fluxo para cada PDF:
    1. cadastrar_documento  -> envia ao Storage e cria o registro
    2. processar_documento  -> extrai texto, gera embeddings e salva chunks
Depois cria a conversa e a vincula aos documentos (conversa_documento).

Se qualquer etapa falhar, tudo o que já foi criado nesta requisição
(chunks, documentos e arquivos no Storage) é removido.
"""

from pathlib import PurePath

from sqlalchemy.orm import Session

from api.models import Conversa, ConversaDocumento, Documento, DocumentoChunk
from api.services.documento_service import BUCKET, cadastrar_documento
from api.services.processamento_documento_service import processar_documento
from api.supabase_client import supabase

# Limites de upload
TAMANHO_MAXIMO_MB = 20
TAMANHO_MAXIMO_BYTES = TAMANHO_MAXIMO_MB * 1024 * 1024
MAXIMO_ARQUIVOS = 5

ASSINATURA_PDF = b"%PDF-"


class ArquivoInvalido(ValueError):
    """Arquivo recusado pela validação (vira HTTP 4xx)."""

    def __init__(self, mensagem: str, status_code: int = 422):
        super().__init__(mensagem)
        self.status_code = status_code


def normalizar_nome_arquivo(nome: str | None) -> str:
    # Remove qualquer caminho enviado pelo navegador (ex.: C:\pasta\a.pdf)
    nome = PurePath((nome or "").replace("\\", "/")).name.strip()

    return nome[:255] or "documento.pdf"


def validar_pdf(nome_arquivo: str, conteudo: bytes) -> None:
    if not nome_arquivo.lower().endswith(".pdf"):
        raise ArquivoInvalido(
            f"'{nome_arquivo}': apenas arquivos PDF são permitidos.",
            status_code=415
        )

    if not conteudo:
        raise ArquivoInvalido(f"'{nome_arquivo}': o arquivo está vazio.")

    if len(conteudo) > TAMANHO_MAXIMO_BYTES:
        raise ArquivoInvalido(
            f"'{nome_arquivo}': o arquivo excede o limite de "
            f"{TAMANHO_MAXIMO_MB} MB.",
            status_code=413
        )

    # Confere o conteúdo, não só a extensão
    if not conteudo[:1024].lstrip().startswith(ASSINATURA_PDF):
        raise ArquivoInvalido(
            f"'{nome_arquivo}': o conteúdo não é um PDF válido.",
            status_code=415
        )


def remover_documentos(db: Session, documentos: list[tuple[int, str]]) -> None:
    """
    Desfaz documentos criados nesta requisição (banco e Storage).
    Recebe pares (id_documento, caminho_arquivo).
    """
    if not documentos:
        return

    ids = [id_documento for id_documento, _ in documentos]
    caminhos = [caminho for _, caminho in documentos]

    db.rollback()

    db.query(DocumentoChunk).filter(
        DocumentoChunk.id_documento.in_(ids)
    ).delete(synchronize_session=False)

    db.query(Documento).filter(
        Documento.id_documento.in_(ids)
    ).delete(synchronize_session=False)

    db.commit()

    try:
        supabase.storage.from_(BUCKET).remove(caminhos)
    except Exception:
        # A falha original é mais importante; o arquivo órfão
        # no Storage não afeta o funcionamento da aplicação.
        pass


def titulo_padrao(nomes_arquivos: list[str]) -> str:
    titulo = nomes_arquivos[0]

    if titulo.lower().endswith(".pdf"):
        titulo = titulo[:-4]

    if len(nomes_arquivos) > 1:
        titulo += f" (+{len(nomes_arquivos) - 1})"

    return titulo[:150]


def criar_conversa_com_documentos(
    db: Session,
    id_usuario: int,
    arquivos: list[tuple[str, bytes]],
    titulo: str | None = None
) -> Conversa:
    # Pares (id_documento, caminho_arquivo) guardados como valores simples:
    # os commits internos expiram os objetos da sessão.
    documentos_criados: list[tuple[int, str]] = []

    try:
        for nome_arquivo, conteudo in arquivos:
            documento = cadastrar_documento(
                db=db,
                arquivo=conteudo,
                nome_arquivo=nome_arquivo,
                id_usuario=id_usuario
            )
            id_documento = documento.id_documento
            documentos_criados.append((id_documento, documento.caminho_arquivo))

            resultado = processar_documento(
                db=db,
                id_documento=id_documento
            )

            if resultado["total_chunks"] == 0:
                raise ArquivoInvalido(
                    f"'{nome_arquivo}': não foi possível extrair texto deste PDF."
                )

        conversa = Conversa(
            id_usuario=id_usuario,
            titulo=(titulo or "").strip()[:150]
            or titulo_padrao([nome for nome, _ in arquivos])
        )
        db.add(conversa)
        db.flush()

        for id_documento, _ in documentos_criados:
            db.add(ConversaDocumento(
                id_conversa=conversa.id_conversa,
                id_documento=id_documento
            ))

        db.commit()
        db.refresh(conversa)

        return conversa

    except Exception:
        remover_documentos(db, documentos_criados)
        raise
