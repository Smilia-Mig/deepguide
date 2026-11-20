import uuid
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer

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


def salvar_no_qdrant(tenant_id: str, texto: str, nome_arquivo: str):
    """Vetoriza o texto e salva no Qdrant com a chave de isolamento tenant_id."""
    inicializar_colecao()
    
    vetor = encoder.encode(texto).tolist()
    point_id = str(uuid.uuid4())
    
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            models.PointStruct(
                id=point_id,
                vector=vetor,
                payload={
                    "tenant_id": tenant_id,  # CHAVE DO ISOLAMENTO
                    "nome_arquivo": nome_arquivo,
                    "texto": texto
                }
            )
        ]
    )
    return point_id


def buscar_no_qdrant(tenant_id: str, query: str, limit: int = 3):
    """Busca vetores similares FILTRANDO obrigatoriamente pelo tenant_id."""
    inicializar_colecao()
    vetor_query = encoder.encode(query).tolist()
    
    filtro_tenant = models.Filter(
        must=[
            models.FieldCondition(
                key="tenant_id",
                match=models.MatchValue(value=tenant_id)
            )
        ]
    )
    
    # Atualizado para query_points (padrão do qdrant-client 1.19+)
    resultados = client.query_points(
        collection_name=COLLECTION_NAME,
        query=vetor_query,
        query_filter=filtro_tenant,
        limit=limit
    ).points
    
    return [
        {
            "score": r.score,
            "texto": r.payload.get("texto"),
            "arquivo": r.payload.get("nome_arquivo")
        }
        for r in resultados
    ]