from pathlib import Path

from api.services.pdf_service import extrair_texto_pdf
from api.services.chunk_service import dividir_em_chunks
from api.services.embedding_service import gerar_embeddings


arquivo = Path("sandbox/material_teste.pdf")

with open(arquivo, "rb") as pdf:
    conteudo = pdf.read()

paginas = extrair_texto_pdf(conteudo)

chunks = dividir_em_chunks(paginas)

embeddings = gerar_embeddings(chunks)

print(f"Total de chunks: {len(chunks)}")
print(f"Total de embeddings: {len(embeddings)}")

for item in embeddings:
    print(f"\nPágina: {item['pagina']}")
    print(f"Chunk: {item['chunk']}")
    print(f"Dimensões do vetor: {len(item['embedding'])}")
    print(f"Primeiros 5 números: {item['embedding'][:5]}")