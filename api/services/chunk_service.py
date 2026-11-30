def dividir_em_chunks(paginas, tamanho_chunk=1000, sobreposicao=150):
    if tamanho_chunk <= 0:
        raise ValueError("O tamanho do chunk deve ser positivo.")

    if sobreposicao < 0 or sobreposicao >= tamanho_chunk:
        raise ValueError("A sobreposição deve ser menor que o tamanho do chunk.")

    chunks = []
    contador = 1

    for pagina in paginas:
        texto = pagina["texto"].strip()
        numero_pagina = pagina["pagina"]

        inicio = 0

        while inicio < len(texto):
            fim = min(inicio + tamanho_chunk, len(texto))

            if fim < len(texto):
                limite = inicio + int(tamanho_chunk * 0.7)
                quebra = texto.rfind(" ", limite, fim)

                if quebra > inicio:
                    fim = quebra

            trecho = texto[inicio:fim].strip()

            if trecho:
                chunks.append({
                    "pagina": numero_pagina,
                    "chunk": contador,
                    "texto": trecho
                })

                contador += 1

            if fim >= len(texto):
                break

            proximo_inicio = max(inicio + 1, fim - sobreposicao)

            while (
                proximo_inicio < fim
                and not texto[proximo_inicio].isspace()
            ):
                proximo_inicio += 1

            inicio = proximo_inicio

    return chunks