import io
from pathlib import Path
from typing import Union

import pandas as pd
from pypdf import PdfReader
from docx import Document


def _extrair_docx(conteudo: bytes) -> str:
    """Extrai parágrafos (preservando títulos como Markdown) e tabelas de um .docx."""
    doc = Document(io.BytesIO(conteudo))
    partes = []

    for bloco in doc.element.body:
        tag = bloco.tag.split("}")[-1]

        if tag == "p":
            # Encontra o objeto Paragraph correspondente
            paragrafo = next((p for p in doc.paragraphs if p._element is bloco), None)
            if paragrafo is None:
                continue
            texto = paragrafo.text.strip()
            if not texto:
                continue

            estilo = (paragrafo.style.name or "").lower() if paragrafo.style else ""
            if "heading 1" in estilo or "título 1" in estilo or "title" in estilo:
                partes.append(f"# {texto}")
            elif "heading 2" in estilo or "título 2" in estilo:
                partes.append(f"## {texto}")
            elif "heading" in estilo or "título" in estilo:
                partes.append(f"### {texto}")
            else:
                partes.append(texto)

        elif tag == "tbl":
            tabela = next((t for t in doc.tables if t._element is bloco), None)
            if tabela is None:
                continue
            linhas_tabela = []
            for row in tabela.rows:
                celulas = [c.text.strip().replace("\n", " ") for c in row.cells]
                if any(celulas):
                    linhas_tabela.append(" | ".join(celulas))
            if linhas_tabela:
                partes.append("\n".join(linhas_tabela))

    return "\n\n".join(partes)


def _extrair_pdf(conteudo: bytes) -> str:
    """Extrai texto de todas as páginas de um .pdf."""
    leitor = PdfReader(io.BytesIO(conteudo))
    partes = []

    for idx, pagina in enumerate(leitor.pages, start=1):
        texto = (pagina.extract_text() or "").strip()
        if texto:
            partes.append(f"## Página {idx}\n{texto}")

    return "\n\n".join(partes)


def _extrair_excel(conteudo: bytes) -> str:
    """Extrai planilhas de um .xlsx convertendo cada aba em linhas legíveis."""
    excel = pd.ExcelFile(io.BytesIO(conteudo), engine="openpyxl")
    partes = []

    for aba in excel.sheet_names:
        df = excel.parse(aba).dropna(how="all")
        if df.empty:
            continue
        linhas = [f"## Planilha: {aba}"]
        for _, linha in df.iterrows():
            itens = [
                f"{col}: {str(val).strip()}"
                for col, val in linha.items()
                if pd.notna(val) and str(val).strip() != ""
            ]
            if itens:
                linhas.append(" | ".join(itens))
        partes.append("\n".join(linhas))

    return "\n\n".join(partes)


def _extrair_csv(conteudo: bytes) -> str:
    """Extrai linhas de um .csv."""
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            texto_csv = conteudo.decode(encoding)
            df = pd.read_csv(io.StringIO(texto_csv)).dropna(how="all")
            break
        except UnicodeDecodeError:
            continue
    else:
        return ""

    linhas = []
    for _, linha in df.iterrows():
        itens = [
            f"{col}: {str(val).strip()}"
            for col, val in linha.items()
            if pd.notna(val) and str(val).strip() != ""
        ]
        if itens:
            linhas.append(" | ".join(itens))

    return "\n".join(linhas)


def _extrair_texto_puro(conteudo: bytes) -> str:
    """Decodifica arquivos .txt ou .md."""
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return conteudo.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("Não foi possível decodificar o arquivo de texto.")


def extrair_texto_de_bytes(conteudo: bytes, nome_arquivo: str) -> str:
    """Identifica a extensão do arquivo e extrai o texto estruturado."""
    extensao = Path(nome_arquivo or "").suffix.lower()

    if extensao == ".docx":
        return _extrair_docx(conteudo)
    if extensao == ".pdf":
        return _extrair_pdf(conteudo)
    if extensao == ".xlsx":
        return _extrair_excel(conteudo)
    if extensao == ".csv":
        return _extrair_csv(conteudo)
    if extensao in (".txt", ".md"):
        return _extrair_texto_puro(conteudo)

    raise ValueError(f"Formato de arquivo não suportado: '{extensao or 'sem extensão'}'.")


async def extrair_texto(file) -> str:
    """Função assíncrona compatível com UploadFile do FastAPI."""
    conteudo = await file.read()
    return extrair_texto_de_bytes(conteudo, file.filename or "arquivo")