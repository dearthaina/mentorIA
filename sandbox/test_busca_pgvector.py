from api.database import SessionLocal
from api.services.busca_semantica_service import buscar_chunks_relevantes


db = SessionLocal()

try:
    pergunta = "Por que os terremotos no Brasil geralmente são menos intensos?"

    resultados = buscar_chunks_relevantes(
        db=db,
        pergunta=pergunta,
        ids_documentos=[11],
        quantidade=5
    )

    print("\n========== BUSCA COM PGVECTOR ==========")

    for trecho in resultados:
        print("\nDocumento:", trecho["documento"])
        print("Página:", trecho["pagina"])
        print("Similaridade:", round(trecho["similaridade"], 4))
        print("Texto:", trecho["texto"])

finally:
    db.close()