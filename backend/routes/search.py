from fastapi import APIRouter, Header, HTTPException
from services.qdrant import buscar_no_qdrant

router = APIRouter(prefix="/search", tags=["Busca Vetorial"])

@router.post("/")
async def realizar_busca(query: str, x_tenant_id: str = Header(...)):
    """
    Endpoint de busca por similaridade vetorial com isolamento de tenant.
    """
    if not x_tenant_id:
        raise HTTPException(status_code=400, detail="O Header X-Tenant-ID é obrigatório.")
        
    resultados = buscar_no_qdrant(tenant_id=x_tenant_id, query=query)
    return {"tenant": x_tenant_id, "resultados": resultados}