import uuid
from typing import List, Dict, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer

from services.chunking import gerar_chunks_hibridos

# Conecta ao container do Qdrant na rede interna do Docker
client = QdrantClient(host="qdrant", port=6333)
COLLECTION_NAME = "conhecimento"

# Modelo multilíngue de embeddings (384 dimensões - ideal para português)
encoder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def inicializar_colecao():
    """Garante que a coleção exista no Qdrant com suporte a similaridade por cosseno."""
    colecoes = client.get_collections().collections
    nomes = [c.name for c in colecoes]

    if COLLECTION_NAME not in nomes:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=384,
                distance=models.Distance.COSINE
            )
        )


def salvar_chunks_no_qdrant(
    tenant_id: str,
    chunks: List[Dict],
    nome_arquivo: str
) -> List[str]:
    """Vetoriza texto_para_embedding (filho + prefixo) e salva texto_pai + metadados no payload."""
    inicializar_colecao()

    if not chunks:
        return []

    textos_embedding = [c["texto_para_embedding"] for c in chunks]
    vetores = encoder.encode(textos_embedding).tolist()

    pontos = []
    ids_salvos = []

    for chunk, vetor in zip(chunks, vetores):
        point_id = str(uuid.uuid4())
        ids_salvos.append(point_id)

        pontos.append(
            models.PointStruct(
                id=point_id,
                vector=vetor,
                payload={
                    "tenant_id": tenant_id,  # CHAVE DO ISOLAMENTO
                    "nome_arquivo": nome_arquivo,
                    "parent_id": chunk.get("parent_id"),
                    "chunk_index": chunk.get("chunk_index"),
                    "secao": chunk.get("secao"),
                    "departamento": chunk.get("departamento"),
                    "tipo_documento": chunk.get("tipo_documento"),
                    "nivel": chunk.get("nivel"),
                    "texto_child": chunk.get("texto_child"),
                    "texto_pai": chunk.get("texto_pai"),
                    "texto": chunk.get("texto_pai"),  # compatibilidade com consumidores antigos
                }
            )
        )

    client.upsert(collection_name=COLLECTION_NAME, points=pontos)
    return ids_salvos


def salvar_no_qdrant(
    tenant_id: str,
    texto: str,
    nome_arquivo: str,
    departamento: str = "Geral",
    tipo_documento: str = "Manual",
    nivel: str = "onboarding",
):
    """Gera chunks híbridos a partir do texto e salva no Qdrant com isolamento por tenant_id."""
    chunks = gerar_chunks_hibridos(
        texto=texto,
        nome_arquivo=nome_arquivo,
        departamento=departamento,
        tipo_documento=tipo_documento,
        nivel=nivel,
    )
    return salvar_chunks_no_qdrant(
        tenant_id=tenant_id,
        chunks=chunks,
        nome_arquivo=nome_arquivo,
    )


def buscar_no_qdrant(
    tenant_id: str,
    query: str,
    limit: int = 3,
    departamento: Optional[str] = None,
):
    """Busca vetores similares FILTRANDO obrigatoriamente pelo tenant_id e devolve o chunk pai."""
    inicializar_colecao()
    vetor_query = encoder.encode(query).tolist()

    condicoes = [
        models.FieldCondition(
            key="tenant_id",
            match=models.MatchValue(value=tenant_id)
        )
    ]

    if departamento:
        condicoes.append(
            models.FieldCondition(
                key="departamento",
                match=models.MatchValue(value=departamento)
            )
        )

    filtro_tenant = models.Filter(must=condicoes)

    # Atualizado para query_points (padrão do qdrant-client 1.19+)
    resultados = client.query_points(
        collection_name=COLLECTION_NAME,
        query=vetor_query,
        query_filter=filtro_tenant,
        limit=limit
    ).points

    vistos = set()
    saida = []

    for r in resultados:
        parent_id = r.payload.get("parent_id")
        if parent_id and parent_id in vistos:
            continue
        if parent_id:
            vistos.add(parent_id)

        saida.append({
            "score": r.score,
            "secao": r.payload.get("secao"),
            "departamento": r.payload.get("departamento"),
            "arquivo": r.payload.get("nome_arquivo"),
            "texto": r.payload.get("texto_pai") or r.payload.get("texto"),
        })

    return saida