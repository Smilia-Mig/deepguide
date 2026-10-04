from fastapi import APIRouter, UploadFile, File, Form
from services.extractor import extrair_texto
from services.qdrant import salvar_no_qdrant

router = APIRouter(prefix="/admin", tags=["Admin Upload"])

@router.post("/upload")
async def upload_documento(
    tenant_id: str = Form(...), 
    file: UploadFile = File(...)
):
    texto = await extrair_texto(file)
    salvar_no_qdrant(tenant_id=tenant_id, texto=texto, nome_arquivo=file.filename)
    return {"status": "sucesso", "tenant": tenant_id, "arquivo": file.filename}