from api.database import SessionLocal
from api.models import Documento
from api.services.processamento_documento_service import processar_documento


db = SessionLocal()

try:
    documento = (
        db.query(Documento)
        .filter(Documento.nome_arquivo == "teste.pdf")
        .order_by(Documento.id_documento.desc())
        .first()
    )

    if not documento:
        raise ValueError("Documento de teste não encontrado.")

    resultado = processar_documento(
        db=db,
        id_documento=documento.id_documento
    )

    print("Processamento concluído!")
    print("ID:", resultado["id_documento"])
    print("Páginas:", resultado["total_paginas"])
    print("Chunks:", resultado["total_chunks"])

finally:
    db.close()