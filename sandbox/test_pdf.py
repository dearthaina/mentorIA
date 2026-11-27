
from pathlib import Path

from api.services.pdf_service import extrair_texto_pdf
from api.services.chunk_service import dividir_em_chunks


arquivo = Path("sandbox/material_teste.pdf")

with open(arquivo, "rb") as pdf:
    conteudo = pdf.read()

paginas = extrair_texto_pdf(conteudo)

print(f"Total de páginas lidas: {len(paginas)}")

chunks = dividir_em_chunks(paginas)

print(f"\nTotal de chunks gerados: {len(chunks)}")

for item in chunks:
    print(f"\nPágina: {item['pagina']}")
    print(f"Chunk: {item['chunk']}")
    print(f"Caracteres: {len(item['texto'])}")
    print(item["texto"][:200])
