from sqlalchemy.orm import Session

from api.models import Documento, DocumentoChunk
from api.supabase_client import supabase

from api.services.pdf_service import extrair_texto_pdf
from api.services.chunk_service import dividir_em_chunks
from api.services.embedding_service import gerar_embeddings


BUCKET = "documentos-mentoria"


def processar_documento(db: Session, id_documento: int):

    # 1. Busca o documento no PostgreSQL
    documento = db.query(Documento).filter(
        Documento.id_documento == id_documento
    ).first()

    if not documento:
        raise ValueError("Documento não encontrado.")

    # 2. Recupera o PDF do Supabase Storage
    arquivo = supabase.storage.from_(BUCKET).download(
        documento.caminho_arquivo
    )

    # 3. Extrai o texto das páginas
    paginas = extrair_texto_pdf(arquivo)

    # 4. Divide o texto em chunks
    chunks = dividir_em_chunks(paginas)

    # 5. Gera os embeddings utilizando Gemini
    resultados = gerar_embeddings(chunks)

    try:
        # 6. Remove chunks anteriores, caso o documento
        # esteja sendo processado novamente
        db.query(DocumentoChunk).filter(
            DocumentoChunk.id_documento == id_documento
        ).delete(synchronize_session=False)

        # 7. Prepara os registros para o PostgreSQL
        novos_chunks = []

        for item in resultados:
            novo_chunk = DocumentoChunk(
                id_documento=id_documento,
                numero_pagina=item["pagina"],
                numero_chunk=item["chunk"],
                conteudo=item["texto"],
                embedding=item["embedding"]
            )

            novos_chunks.append(novo_chunk)

        # 8. Salva todos os chunks no banco
        db.add_all(novos_chunks)
        db.commit()

        return {
            "id_documento": id_documento,
            "total_paginas": len(paginas),
            "total_chunks": len(novos_chunks)
        }

    except Exception:
        db.rollback()
        raise