from sqlalchemy.orm import Session

from api.services.busca_semantica_service import (
    buscar_chunks_relevantes
)
from api.services.llm_service import gerar_resposta


def responder_pergunta(
    db: Session,
    pergunta: str,
    ids_documentos: list[int]
):
    # 1. Buscar os trechos relevantes no PostgreSQL
    trechos = buscar_chunks_relevantes(
        db=db,
        pergunta=pergunta,
        ids_documentos=ids_documentos,
        quantidade=5
    )

    # 2. Gerar resposta utilizando o contexto recuperado
    resposta = gerar_resposta(
        pergunta=pergunta,
        trechos=trechos
    )

    # 3. Retornar resposta e fontes utilizadas
    fontes = [
        {
            "id_documento": trecho["id_documento"],
            "pagina": trecho["pagina"],
            "id_chunk": trecho["id_chunk"]
        }
        for trecho in trechos
    ]

    return {
        "pergunta": pergunta,
        "resposta": resposta,
        "fontes": fontes
    }