from sqlalchemy.orm import Session

from api.models import DocumentoChunk
from api.services.embedding_service import gerar_embedding_pergunta

def buscar_chunks_relevantes(
    db: Session,
    pergunta: str,
    ids_documentos: list[int],
    quantidade: int = 5
):
    if not pergunta.strip():
        raise ValueError("A pergunta não pode estar vazia.")

    if not ids_documentos:
        return []

    # 1. Transformar a pergunta em embedding
    embedding_pergunta = gerar_embedding_pergunta(pergunta)

    # 2. Calcular a distância de cosseno entre
    # o embedding da pergunta e os embeddings dos chunks
    distancia = DocumentoChunk.embedding.cosine_distance(
        embedding_pergunta
    ).label("distancia")

    # 3. Buscar os chunks dos documentos informados,
    # ordenando do mais semelhante para o menos semelhante
    resultados = (
        db.query(DocumentoChunk, distancia)
        .filter(
            DocumentoChunk.id_documento.in_(ids_documentos)
        )
        .order_by(distancia)
        .limit(quantidade)
        .all()
    )

    # 4. Organizar os resultados 
    chunks_encontrados = []

    for chunk, distancia_calculada in resultados:
        chunks_encontrados.append({
            "id_chunk": chunk.id_chunk,
            "id_documento": chunk.id_documento,
            "pagina": chunk.numero_pagina,
            "numero_chunk": chunk.numero_chunk,
            "texto": chunk.conteudo,
            "distancia": float(distancia_calculada),
            "similaridade": 1 - float(distancia_calculada)
        })

    return chunks_encontrados