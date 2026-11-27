from io import BytesIO
from pypdf import PdfReader


def extrair_texto_pdf(arquivo: bytes):
    leitor = PdfReader(BytesIO(arquivo))

    paginas = []

    for numero, pagina in enumerate(leitor.pages, start=1):
        texto = pagina.extract_text() or ""

        if texto.strip():
            paginas.append({
                "pagina": numero,
                "texto": texto
            })

    if not paginas:
        raise ValueError(
            "Não foi possível extrair texto deste PDF."
        )

    return paginas