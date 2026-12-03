import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("A chave GEMINI_API_KEY não foi encontrada.")

cliente = genai.Client(api_key=API_KEY)

MODELO = "gemini-embedding-001"
DIMENSAO = 768

# O Gemini aceita no máximo 100 textos por requisição de embedding.
# Usamos lotes menores para ficar com folga em relação a esse limite.
TAMANHO_LOTE = 50

# Tentativas extras quando o Gemini responde com limite de requisições (429)
# ou instabilidade temporária (5xx).
TENTATIVAS = 3
ESPERA_INICIAL_SEGUNDOS = 5


class ErroEmbedding(Exception):
    """Falha ao gerar embeddings, com mensagem pronta para o usuário."""

    def __init__(self, mensagem: str, limite_atingido: bool = False):
        super().__init__(mensagem)
        self.limite_atingido = limite_atingido


def _embed(contents, task_type):
    espera = ESPERA_INICIAL_SEGUNDOS

    for tentativa in range(1, TENTATIVAS + 1):
        try:
            return cliente.models.embed_content(
                model=MODELO,
                contents=contents,
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    output_dimensionality=DIMENSAO
                )
            )

        except errors.APIError as erro:
            temporario = erro.code == 429 or erro.code >= 500

            if temporario and tentativa < TENTATIVAS:
                time.sleep(espera)
                espera *= 2
                continue

            if erro.code == 429:
                raise ErroEmbedding(
                    "O limite de uso do serviço de embeddings (Gemini) foi "
                    "atingido. Aguarde alguns minutos e tente novamente.",
                    limite_atingido=True
                ) from erro

            if erro.code >= 500:
                raise ErroEmbedding(
                    "O serviço de embeddings (Gemini) está indisponível no "
                    "momento. Tente novamente em instantes."
                ) from erro

            raise ErroEmbedding(
                f"O serviço de embeddings (Gemini) recusou a requisição "
                f"(código {erro.code})."
            ) from erro


def gerar_embeddings(chunks):
    if not chunks:
        return []

    resultados = []

    for inicio in range(0, len(chunks), TAMANHO_LOTE):
        lote = chunks[inicio:inicio + TAMANHO_LOTE]
        textos = [item["texto"] for item in lote]

        resposta = _embed(textos, "RETRIEVAL_DOCUMENT")

        if len(resposta.embeddings) != len(lote):
            raise ErroEmbedding(
                "O serviço de embeddings retornou uma quantidade "
                "inesperada de vetores."
            )

        for item, embedding in zip(lote, resposta.embeddings):
            resultados.append({
                "pagina": item["pagina"],
                "chunk": item["chunk"],
                "texto": item["texto"],
                "embedding": embedding.values
            })

    return resultados


def gerar_embedding_pergunta(pergunta):
    resposta = _embed(pergunta, "RETRIEVAL_QUERY")

    return resposta.embeddings[0].values
