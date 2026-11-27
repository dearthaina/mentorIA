from api.services.embedding_service import gerar_embedding_pergunta
from api.services.faiss_service import (
    carregar_indice,
    buscar_similares
)
from api.services.llm_service import gerar_resposta

pergunta = "Me da um exemplo do uso da agua?"

# 1. Carrega o índice e os metadados salvos
indice, metadados = carregar_indice()

# 2. Transforma a pergunta em embedding
vetor_pergunta = gerar_embedding_pergunta(pergunta)

# 3. Recupera os trechos mais relevantes
trechos = buscar_similares(
    indice,
    metadados,
    vetor_pergunta,
    quantidade=3
)

# 4. Envia a pergunta e os trechos para o Groq
resposta = gerar_resposta(pergunta, trechos)

print("\nPergunta:", pergunta)
print("\nResposta do MentorIA:")
print(resposta)