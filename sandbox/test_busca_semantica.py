from api.database import SessionLocal
from api.services.busca_semantica_service import (
    buscar_chunks_relevantes
)

db = SessionLocal()

try:
    pergunta = "Por que os terremotos no Brasil geralmente são menos intensos?"

    # Troque 11 pelo ID do documento que você processou,
    # caso seja diferente.
    ids_documentos = [11]

    resultados = buscar_chunks_relevantes(
        db=db,
        pergunta=pergunta,
        ids_documentos=ids_documentos,
        quantidade=5
    )

    print("\nPergunta:", pergunta)
    print("\n--- Chunks encontrados ---")

    for item in resultados:
        print(f"\nPágina: {item['pagina']}")
        print(f"Chunk: {item['numero_chunk']}")
        print(f"Similaridade: {item['similaridade']:.4f}")
        print(item["texto"])

finally:
    db.close()