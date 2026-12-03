
from sqlalchemy.orm import Session

from api.models import (
    ConversaDocumento,
    Documento,
    DocumentoChunk
)
from api.services.embedding_service import gerar_embedding_pergunta


QUANTIDADE_TRECHOS = 4


def _formatar_trechos(resultados):
    """
    Organiza os resultados da busca semântica
    no formato esperado pelo serviço de respostas.
    """

    trechos = []

    for chunk, nome_arquivo, distancia_calculada in resultados:
        distancia_calculada = float(distancia_calculada)

        trechos.append({
            "id_chunk": chunk.id_chunk,
            "id_documento": chunk.id_documento,
            "documento": nome_arquivo,
            "pagina": chunk.numero_pagina,
            "numero_chunk": chunk.numero_chunk,
            "texto": chunk.conteudo,
            "distancia": distancia_calculada,
            "similaridade": 1 - distancia_calculada
        })

    return trechos


def buscar_chunks_relevantes(
    db: Session,
    pergunta: str,
    ids_documentos: list[int],
    quantidade: int = 5
):
    """
    Busca os chunks mais semelhantes à pergunta
    dentro de uma lista específica de documentos.
    """

    if not pergunta or not pergunta.strip():
        raise ValueError("A pergunta não pode estar vazia.")

    if not ids_documentos:
        return []

    # 1. Gerar embedding da pergunta
    embedding_pergunta = gerar_embedding_pergunta(pergunta)

    # 2. Calcular distância de cosseno
    distancia = DocumentoChunk.embedding.cosine_distance(
        embedding_pergunta
    ).label("distancia")

    # 3. Buscar chunks nos documentos informados
    resultados = (
        db.query(
            DocumentoChunk,
            Documento.nome_arquivo,
            distancia
        )
        .join(
            Documento,
            Documento.id_documento == DocumentoChunk.id_documento
        )
        .filter(
            DocumentoChunk.id_documento.in_(ids_documentos)
        )
        .order_by(distancia)
        .limit(quantidade)
        .all()
    )

    return _formatar_trechos(resultados)


def buscar_trechos_da_conversa(
    db: Session,
    id_conversa: int,
    vetor_pergunta,
    quantidade: int = QUANTIDADE_TRECHOS
):
    """
    Busca os chunks mais relevantes considerando
    exclusivamente os documentos vinculados à conversa.
    
    O embedding da pergunta já deve estar gerado.
    """

    # 1. Calcular distância de cosseno no pgvector
    distancia = DocumentoChunk.embedding.cosine_distance(
        vetor_pergunta
    ).label("distancia")

    # 2. Consultar somente documentos associados à conversa
    resultados = (
        db.query(
            DocumentoChunk,
            Documento.nome_arquivo,
            distancia
        )
        .join(
            Documento,
            Documento.id_documento == DocumentoChunk.id_documento
        )
        .join(
            ConversaDocumento,
            ConversaDocumento.id_documento == Documento.id_documento
        )
        .filter(
            ConversaDocumento.id_conversa == id_conversa
        )
        .order_by(distancia)
        .limit(quantidade)
        .all()
    )

    # 3. Retornar os trechos formatados
    return _formatar_trechos(resultados)