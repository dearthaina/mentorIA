from pathlib import Path

from api.services.storage_service import upload_pdf

arquivo = Path("sandbox/teste.pdf")

caminho = upload_pdf(
    arquivo=arquivo.read_bytes(),
    nome_arquivo="teste.pdf",
    id_usuario=1
)

print("PDF enviado com sucesso!")
print("Caminho:", caminho)