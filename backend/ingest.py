import argparse
import hashlib
import uuid
from pathlib import Path

from qdrant_client.http import models

from services.chunking import gerar_chunks_hibridos
from services.extractor import extrair_texto_de_bytes
from services.qdrant import COLLECTION_NAME, client, encoder, inicializar_colecao

EXTENSOES_SUPORTADAS = {".txt", ".md", ".docx", ".pdf", ".xlsx", ".csv"}


def _id_deterministico(tenant_id: str, nome_arquivo: str, chunk_index: str) -> str:
    """Gera um UUID estável para permitir reexecução sem duplicar chunks do mesmo arquivo."""
    chave = f"{tenant_id}::{nome_arquivo}::{chunk_index}".encode("utf-8")
    return str(uuid.UUID(hashlib.md5(chave).hexdigest()))


def ingerir_pasta(
    pasta_docs: Path,
    tenant_id: str = "velotech",
    departamento: str = "Geral",
    tipo_documento: str = "Manual",
    nivel: str = "onboarding",
):
    if not pasta_docs.exists():
        raise FileNotFoundError(f"Pasta não encontrada: {pasta_docs}")

    inicializar_colecao()

    arquivos = [
        p for p in sorted(pasta_docs.rglob("*"))
        if p.is_file() and p.suffix.lower() in EXTENSOES_SUPORTADAS
    ]

    if not arquivos:
        print(f"Nenhum arquivo suportado encontrado em: {pasta_docs}")
        return

    for caminho in arquivos:
        nome_arquivo = caminho.name
        try:
            conteudo_bytes = caminho.read_bytes()
            texto = extrair_texto_de_bytes(conteudo_bytes, nome_arquivo)

            if not texto.strip():
                print(f"[AVISO] Sem texto extraído em '{nome_arquivo}' — pulando.")
                continue

            chunks = gerar_chunks_hibridos(
                texto=texto,
                nome_arquivo=nome_arquivo,
                departamento=departamento,
                tipo_documento=tipo_documento,
                nivel=nivel,
            )

            if not chunks:
                print(f"[AVISO] Nenhum chunk gerado para '{nome_arquivo}' — pulando.")
                continue

            textos_emb = [c["texto_para_embedding"] for c in chunks]
            vetores = encoder.encode(textos_emb).tolist()

            pontos = []
            for chunk, vetor in zip(chunks, vetores):
                point_id = _id_deterministico(tenant_id, nome_arquivo, chunk["chunk_index"])
                pontos.append(
                    models.PointStruct(
                        id=point_id,
                        vector=vetor,
                        payload={
                            "tenant_id": tenant_id,
                            "nome_arquivo": nome_arquivo,
                            "parent_id": chunk.get("parent_id"),
                            "chunk_index": chunk.get("chunk_index"),
                            "secao": chunk.get("secao"),
                            "departamento": chunk.get("departamento"),
                            "tipo_documento": chunk.get("tipo_documento"),
                            "nivel": chunk.get("nivel"),
                            "texto_child": chunk.get("texto_child"),
                            "texto_pai": chunk.get("texto_pai"),
                            "texto": chunk.get("texto_pai"),
                        },
                    )
                )

            client.upsert(collection_name=COLLECTION_NAME, points=pontos)
            print(f"[OK] '{nome_arquivo}' -> {len(pontos)} chunk(s) indexado(s) para tenant '{tenant_id}'.")

        except Exception as erro:
            print(f"[ERRO] Falha ao processar '{nome_arquivo}': {erro}")


if __name__ == "__main__":
    pasta_padrao = Path(__file__).resolve().parent / "docs"

    parser = argparse.ArgumentParser(description="Ingestão de documentos para o Qdrant.")
    parser.add_argument("--pasta", type=Path, default=pasta_padrao, help="Caminho da pasta de documentos")
    parser.add_argument("--tenant", type=str, default="velotech", help="Identificador do tenant")
    parser.add_argument("--departamento", type=str, default="Geral", help="Departamento padrão")
    parser.add_argument("--tipo", type=str, default="Manual", help="Tipo de documento padrão")
    parser.add_argument("--nivel", type=str, default="onboarding", help="Nível de acesso/público")

    args = parser.parse_args()
    ingerir_pasta(
        pasta_docs=args.pasta,
        tenant_id=args.tenant,
        departamento=args.departamento,
        tipo_documento=args.tipo,
        nivel=args.nivel,
    )