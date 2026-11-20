from fastapi import UploadFile

async def extrair_texto(file: UploadFile) -> str:
    """
    Função base para extração de texto de arquivos.
    Lê o conteúdo em bytes e converte para string UTF-8.
    """
    conteudo = await file.read()
    try:
        return conteudo.decode("utf-8")
    except Exception:
        return "Conteúdo binário retornado (PDF/DOCX exigirá parser específico)."