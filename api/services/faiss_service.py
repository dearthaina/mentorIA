import json
from pathlib import Path

import faiss
import numpy as np

DIMENSAO = 768

PASTA_ARMAZENAMENTO = (
    Path(__file__).resolve().parents[2] / "storage" / "faiss"
)

ARQUIVO_INDICE = PASTA_ARMAZENAMENTO / "indice.faiss"
ARQUIVO_METADADOS = PASTA_ARMAZENAMENTO / "metadados.json"

def criar_indice():
    return faiss.IndexFlatIP(DIMENSAO)

def adicionar_embeddings(indice, embeddings):
    if not embeddings:
        return indice, []

    vetores = np.array(
        [item["embedding"] for item in embeddings],
        dtype="float32"
    )

    if vetores.shape[1] != DIMENSAO:
        raise ValueError("Dimensão dos embeddings inválida.")

    faiss.normalize_L2(vetores)

    indice.add(vetores)

    metadados = [
        {
            "pagina": item["pagina"],
            "chunk": item["chunk"],
            "texto": item["texto"]
        }
        for item in embeddings
    ]

    return indice, metadados

def salvar_indice(indice, metadados):
    PASTA_ARMAZENAMENTO.mkdir(
        parents=True,
        exist_ok=True
    )

    faiss.write_index(indice, str(ARQUIVO_INDICE))

    with open(ARQUIVO_METADADOS, "w", encoding="utf-8") as arquivo:
        json.dump(
            metadados,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

def carregar_indice():
    indice = faiss.read_index(str(ARQUIVO_INDICE))

    with open(ARQUIVO_METADADOS, "r", encoding="utf-8") as arquivo:
        metadados = json.load(arquivo)

    return indice, metadados

def buscar_similares(indice, metadados, vetor_pergunta, quantidade=3):
    vetor = np.array(
        [vetor_pergunta],
        dtype="float32"
    )

    if vetor.shape[1] != DIMENSAO:
        raise ValueError("Dimensão do vetor da pergunta inválida.")

    faiss.normalize_L2(vetor)

    distancias, indices = indice.search(vetor, quantidade)

    resultados = []

    for distancia, posicao in zip(
        distancias[0],
        indices[0]
    ):
        if posicao == -1:
            continue

        resultados.append({
            **metadados[posicao],
            "similaridade": float(distancia)
        })

    return resultados