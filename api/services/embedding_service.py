import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("A chave GEMINI_API_KEY não foi encontrada.")

cliente = genai.Client(api_key=API_KEY)

def gerar_embeddings(chunks):
    if not chunks:
        return []

    textos = [item["texto"] for item in chunks]

    resposta = cliente.models.embed_content(
        model="gemini-embedding-001",
        contents=textos,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768
        )
    )

    resultados = []

    for item, embedding in zip(chunks, resposta.embeddings):
        resultados.append({
            "pagina": item["pagina"],
            "chunk": item["chunk"],
            "texto": item["texto"],
            "embedding": embedding.values
        })

    return resultados

def gerar_embedding_pergunta(pergunta):
    resposta = cliente.models.embed_content(
        model="gemini-embedding-001",
        contents=pergunta,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=768)
    )

    return resposta.embeddings[0].values