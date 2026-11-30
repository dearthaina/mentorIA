from sqlalchemy.orm import Session

from api.models import Documento
from api.services.storage_service import upload_pdf
from api.supabase_client import supabase

BUCKET = "documentos-mentoria"


def cadastrar_documento(
    db: Session,
    arquivo: bytes,
    nome_arquivo: str,
    id_usuario: int
):
    # 1. Envia o PDF para o Supabase Storage
    caminho = upload_pdf(
        arquivo=arquivo,
        nome_arquivo=nome_arquivo,
        id_usuario=id_usuario
    )

    try:
        # 2. Cria o registro do documento no banco
        documento = Documento(
            id_usuario=id_usuario,
            nome_arquivo=nome_arquivo,
            caminho_arquivo=caminho
        )

        db.add(documento)
        db.commit()
        db.refresh(documento)

        return documento

    except Exception:
        # Se o registro no banco falhar, desfaz a transação
        db.rollback()

        # Remove o PDF que já havia sido enviado ao Storage
        supabase.storage.from_(BUCKET).remove([caminho])

        raise