from api.database import SessionLocal
from api.services.chat_service import responder_pergunta

db = SessionLocal()

try:
    pergunta = "Por que os terremotos no Brasil geralmente são menos intensos?"

    resultado = responder_pergunta(
        db=db,
        pergunta=pergunta,
        ids_documentos=[11]
    )

    print("\n========== MENTORIA ==========")
    print("\nPergunta:")
    print(resultado["pergunta"])

    print("\nResposta:")
    print(resultado["resposta"])

    print("\nFontes utilizadas:")

    for fonte in resultado["fontes"]:
        print(
            f"Documento: {fonte['id_documento']} | "
            f"Página: {fonte['pagina']} | "
            f"Chunk: {fonte['id_chunk']}"
        )

finally:
    db.close()