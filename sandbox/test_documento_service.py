from pathlib import Path

from api.database import SessionLocal
from api.services.documento_service import cadastrar_documento

arquivo = Path("sandbox/teste.pdf")

db = SessionLocal()

try:
    documento = cadastrar_documento(
        db=db,
        arquivo=arquivo.read_bytes(),
        nome_arquivo="teste.pdf",
        id_usuario=1
    )

    print("Documento cadastrado com sucesso!")
    print("ID:", documento.id_documento)
    print("Nome:", documento.nome_arquivo)
    print("Caminho:", documento.caminho_arquivo)

finally:
    db.close()