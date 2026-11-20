# Deep Guide — Assistente Corporativo RAG Multi-Tenant

Sistema de recuperação de informação e suporte ao onboarding corporativo baseado em **RAG** (Busca Aumentada por Geração) com isolamento lógico por organização (`tenant_id`), alinhado a boas práticas de segurança e privacidade de dados (LGPD / OWASP).

## 1. Estrutura do Projeto

```text
deep-guide/
├── backend/
│   ├── main.py                  # Rotas da API FastAPI (/admin/upload, /search/, /chat/enviar, /health)
│   ├── extractor.py             # Extração de conteúdo de arquivos enviados (UploadFile)
│   ├── services/
│   │   └── qdrant.py            # Geração de embeddings (384 dims), salvamento e busca filtrada por tenant_id
│   ├── Dockerfile               # Build da imagem Python do backend
│   └── requirements.txt         # Dependências (FastAPI, Uvicorn, qdrant-client, sentence-transformers, etc.)
├── frontend/                    # Interface web da aplicação
└── docker-compose.yml           # Orquestração dos serviços (backend, qdrant e banco de dados)
```

## 2. Como Rodar o Projeto

### Pré-requisitos
* **Docker** e **Docker Compose** instalados e ativos.
* **Git** configurado na máquina.

### Passos de execução
1. Clone o repositório e acesse a pasta do projeto:
   ```bash
   git clone <URL_DO_SEU_REPOSITORIO>
   cd <PASTA_DO_PROJETO>
   ```
2. Suba os containers em segundo plano:
   ```bash
   docker compose up -d --build
   ```
3. Verifique se o serviço do backend está respondendo:
   * **Health Check:** `http://localhost:8000/health` (retorna `{"status": "online"}`)
   * **Documentação Interativa (Swagger UI):** `http://localhost:8000/docs`
   * **Interface Web (Frontend):** `http://localhost:3000` (ou `http://localhost:5173`, conforme configuração local)

## 3. Lógica do Sistema (Pipeline RAG e Isolamento Multi-Tenant)

1. **Ingestão de Documentos (`POST /admin/upload`):**
   * Recebe o arquivo (`file`) e o identificador da organização (`tenant_id`).
   * Passa o arquivo pela função `extrair_texto` em `extractor.py`.
2. **Geração de Embeddings e Armazenamento (`services/qdrant.py`):**
   * Garante a existência da coleção `conhecimento` no **Qdrant** com vetores de **384 dimensões** e similaridade por cosseno (`COSINE`), usando o modelo `paraphrase-multilingual-MiniLM-L12-v2`.
   * Grava cada ponto (`PointStruct`) no Qdrant salvando `tenant_id`, `nome_arquivo` e `texto` dentro do `payload`.
3. **Busca Vetorial Isolada (`POST /search/`):**
   * Recebe a pergunta (`query`) e o cabeçalho obrigatório `x-tenant-id`.
   * Gera o embedding da consulta e executa a busca com `client.query_points(...)` aplicando um filtro estrito (`must: FieldCondition(key="tenant_id", match=MatchValue(value=tenant_id))`).
   * Garante que consultas feitas por um tenant retornem apenas registros daquele mesmo tenant (sem vazamento entre empresas).