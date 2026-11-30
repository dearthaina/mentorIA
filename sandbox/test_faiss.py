from pathlib import Path

from api.services.pdf_service import extrair_texto_pdf
from api.services.chunk_service import dividir_em_chunks
from api.services.embedding_service import (
    gerar_embeddings,
    gerar_embedding_pergunta
)
from api.services.faiss_service import (
    criar_indice,
    adicionar_embeddings,
    salvar_indice,
    carregar_indice,
    buscar_similares
)


# 1. Ler PDF
arquivo = Path("sandbox/material_teste.pdf")

with open(arquivo, "rb") as pdf:
    conteudo = pdf.read()

paginas = extrair_texto_pdf(conteudo)

# 2. Dividir em chunks
chunks = dividir_em_chunks(paginas)

# 3. Gerar embeddings dos documentos
embeddings = gerar_embeddings(chunks)

# 4. Criar índice e adicionar os vetores
indice = criar_indice()

indice, metadados = adicionar_embeddings(
    indice,
    embeddings
)

# 5. Salvar índice e metadados
salvar_indice(indice, metadados)

# 6. Carregar índice
indice, metadados = carregar_indice()

# 7. Criar embedding da pergunta
pergunta = "Por que a água é importante para o corpo humano?"

vetor_pergunta = gerar_embedding_pergunta(pergunta)

# 8. Pesquisar chunks semelhantes
resultados = buscar_similares(
    indice,
    metadados,
    vetor_pergunta,
    quantidade=3
)

# 9. Exibir resultados
print(f"\nPergunta: {pergunta}")

for resultado in resultados:
    print("\n--- Resultado ---")
    print(f"Página: {resultado['pagina']}")
    print(f"Chunk: {resultado['chunk']}")
    print(f"Similaridade: {resultado['similaridade']:.4f}")
    print(resultado["texto"]) 