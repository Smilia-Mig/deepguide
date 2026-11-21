import re
from typing import List, Dict, Optional


def limpar_texto(texto: str) -> str:
    """Remove excesso de espaços e quebras de linha preservando estrutura de parágrafos."""
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def _eh_cabecalho(linha: str) -> bool:
    """Identifica títulos Markdown, numeração de seção (1., 1.1) ou títulos curtos em caixa alta."""
    s = linha.strip()
    if not s or len(s) > 100:
        return False
    if s.startswith("#"):
        return True
    if re.match(r"^(\d+\.)+\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]", s):
        return True
    if s.isupper() and len(s.split()) >= 2 and not s.endswith("."):
        return True
    return False


def dividir_por_secoes(texto: str) -> List[Dict[str, str]]:
    """
    Etapa 1 (Chunking Estrutural):
    Agrupa o texto por seções/títulos para manter tutoriais e POPs coesos.
    """
    texto_limpo = limpar_texto(texto)
    linhas = texto_limpo.split("\n")

    secoes: List[Dict[str, str]] = []
    titulo_atual = "Introdução / Geral"
    buffer_atual: List[str] = []

    for linha in linhas:
        if _eh_cabecalho(linha):
            if buffer_atual:
                conteudo = "\n".join(buffer_atual).strip()
                if conteudo:
                    secoes.append({"titulo": titulo_atual, "conteudo": conteudo})
                buffer_atual = []
            titulo_atual = linha.lstrip("#").strip()
        else:
            buffer_atual.append(linha)

    if buffer_atual:
        conteudo = "\n".join(buffer_atual).strip()
        if conteudo:
            secoes.append({"titulo": titulo_atual, "conteudo": conteudo})

    # Fallback: se o documento não tiver títulos detectáveis, retorna como seção única
    if not secoes and texto_limpo:
        secoes.append({"titulo": "Conteúdo Geral", "conteudo": texto_limpo})

    return secoes


def _fatiar_texto(texto: str, tamanho: int, overlap: int) -> List[str]:
    """Quebra textos longos respeitando limites de palavras com sobreposição."""
    if len(texto) <= tamanho:
        return [texto]

    pedacos = []
    inicio = 0
    while inicio < len(texto):
        fim = inicio + tamanho
        if fim < len(texto):
            # Evita cortar uma palavra no meio
            ultimo_espaco = texto.rfind(" ", inicio, fim)
            if ultimo_espaco > inicio + (tamanho // 2):
                fim = ultimo_espaco

        trecho = texto[inicio:fim].strip()
        if trecho:
            pedacos.append(trecho)

        if fim >= len(texto):
            break
        inicio = max(fim - overlap, inicio + 1)

    return pedacos


def gerar_chunks_hibridos(
    texto: str,
    nome_arquivo: str,
    departamento: str = "Geral",
    tipo_documento: str = "Manual",
    nivel: str = "onboarding",
    tamanho_pai: int = 1200,
    tamanho_filho: int = 350,
    overlap_filho: int = 60,
) -> List[Dict]:
    """
    Pipeline Híbrido:
    1. Divide estruturalmente por seções (chunks Pais).
    2. Quebra cada Pai em trechos menores de busca (chunks Filhos).
    3. Injeta Prefixo Contextual para vetorização semântica.
    """
    secoes = dividir_por_secoes(texto)
    resultado_final: List[Dict] = []

    for idx_secao, secao in enumerate(secoes):
        titulo = secao["titulo"]
        # Garante que seções gigantes não ultrapassem o limite do contexto pai
        blocos_pai = _fatiar_texto(secao["conteudo"], tamanho=tamanho_pai, overlap=120)

        for idx_pai, texto_pai in enumerate(blocos_pai):
            parent_id = f"{nome_arquivo}::sec_{idx_secao}_p_{idx_pai}"
            filhos = _fatiar_texto(texto_pai, tamanho=tamanho_filho, overlap=overlap_filho)

            for idx_filho, texto_child in enumerate(filhos):
                prefixo = (
                    f"Documento: {nome_arquivo} | "
                    f"Área: {departamento} | "
                    f"Tipo: {tipo_documento} | "
                    f"Seção: {titulo}"
                )
                texto_para_embedding = f"{prefixo}\n{texto_child}"

                resultado_final.append({
                    "parent_id": parent_id,
                    "chunk_index": f"{idx_secao}.{idx_pai}.{idx_filho}",
                    "secao": titulo,
                    "departamento": departamento,
                    "tipo_documento": tipo_documento,
                    "nivel": nivel,
                    "texto_para_embedding": texto_para_embedding,
                    "texto_child": texto_child,
                    "texto_pai": f"[{titulo}]\n{texto_pai}",
                })

    return resultado_final