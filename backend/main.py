from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from routes.upload import router as upload_router
from routes.search import router as search_router
from security import higienizar_texto

app = FastAPI(
    title="Deep Guide API",
    description="API Central de Orquestração e Segurança do Deep Guide",
    version="1.0.0"
)

# Registra as rotas da aplicação
app.include_router(upload_router)
app.include_router(search_router)


@app.get("/health")
async def health_check():
    return {
        "status": "online"
    }


# Modelo Pydantic para validar a entrada estritamente como texto
class MensagemUsuario(BaseModel):
    texto: str


@app.post("/chat/enviar")
async def enviar_mensagem(payload: MensagemUsuario):
    if not payload.texto.strip():
        raise HTTPException(status_code=400, detail="O texto não pode ser vazio.")
        
    # Executa a higienização obrigatória antes de qualquer outro processamento
    texto_seguro = higienizar_texto(payload.texto)
    
    return {
        "status": "higienizado",
        "texto_original": payload.texto,
        "texto_seguro": texto_seguro
    }