"""
Busca semântica restrita aos documentos de uma conversa.

O índice FAISS é montado em memória, a cada pergunta, apenas com os
chunks (já salvos no pgvector) dos documentos vinculados à conversa
pela tabela conversa_documento. Assim, uma conversa nunca recupera
trechos de PDFs de outra conversa ou de outro usuário.

O arquivo global storage/faiss NÃO é usado aqui.
"""

from sqlalchemy.orm import Session

from api.models import ConversaDocumento, Documento, DocumentoChunk
from api.services.faiss_service import (
    adicionar_embeddings,
    buscar_similares,
    criar_indice
)

QUANTIDADE_TRECHOS = 4


def buscar_trechos_da_conversa(
    db: Session,
    id_conversa: int,
    vetor_pergunta,
    quantidade: int = QUANTIDADE_TRECHOS
):
    linhas = (
        db.query(DocumentoChunk, Documento.nome_arquivo)
        .join(Documento, Documento.id_documento == DocumentoChunk.id_documento)
        .join(
            ConversaDocumento,
            ConversaDocumento.id_documento == Documento.id_documento
        )
        .filter(ConversaDocumento.id_conversa == id_conversa)
        .order_by(DocumentoChunk.id_documento, DocumentoChunk.numero_chunk)
        .all()
    )

    if not linhas:
        return []

    embeddings = [
        {
            "pagina": chunk.numero_pagina,
            "chunk": chunk.numero_chunk,
            "texto": chunk.conteudo,
            "embedding": chunk.embedding
        }
        for chunk, _ in linhas
    ]

    indice = criar_indice()
    indice, metadados = adicionar_embeddings(indice, embeddings)

    # Os metadados seguem a mesma ordem dos embeddings: acrescentamos
    # o documento de origem para a resposta poder citá-lo.
    for item, (chunk, nome_arquivo) in zip(metadados, linhas):
        item["id_documento"] = chunk.id_documento
        item["documento"] = nome_arquivo

    return buscar_similares(
        indice,
        metadados,
        vetor_pergunta,
        quantidade=min(quantidade, len(metadados))
    )
