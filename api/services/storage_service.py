from uuid import uuid4

from api.supabase_client import supabase

BUCKET = "documentos-mentoria"


def upload_pdf(arquivo: bytes, nome_arquivo: str, id_usuario: int) -> str:
    extensao = nome_arquivo.rsplit(".", 1)[-1].lower()

    if extensao != "pdf":
        raise ValueError("Apenas arquivos PDF são permitidos.")

    caminho = f"{id_usuario}/{uuid4()}.pdf"

    supabase.storage.from_(BUCKET).upload(
        path=caminho,
        file=arquivo,
        file_options={
            "content-type": "application/pdf",
            "upsert": "false"
        }
    )

    return caminho