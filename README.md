# Deep Guide — Assistente Corporativo RAG Multi-Tenant

Sistema de recuperação de informação e suporte ao onboarding corporativo baseado em **RAG** com isolamento lógico por organização (`tenant_id`).

## 1. Estrutura do Projeto

```text
DeepGuide/
├── backend/
│   ├── docs/                    # Documentos da base de conhecimento (ex.: VeloTech)
│   ├── docker/                  # Arquivos auxiliares de container/deploy
│   ├── models/                  # Modelos e schemas de dados
│   ├── routes/                  # Rotas da API FastAPI (/admin/upload, /search/, /chat/enviar, /health)
│   ├── services/
│   │   ├── chunking.py          # Limpeza, chunking estrutural, parent-child e prefixo contextual
│   │   ├── extractor.py         # Extração de conteúdo (.docx, .xlsx, .csv, .txt, .md, .pdf)
│   │   └── qdrant.py            # Embeddings (384 dims), upsert e busca filtrada por tenant_id
│   ├── ingest.py                # Script de ingestão em lote para o Qdrant
│   ├── main.py                  # Aplicação FastAPI principal
│   └── requirements.txt         # Dependências Python
├── database/                    # Scripts e configurações de banco de dados (quando aplicável)
├── docs/                        # Documentação técnica e do projeto
├── tests/                       # Testes automatizados (ex.: isolamento multi-tenant)
├── .env.example                 # Modelo de variáveis de ambiente
├── docker-compose.yml           # Orquestração dos serviços (backend, qdrant, postgres)
└── README.md
```

## 2. Como Rodar o Projeto

### Pré-requisitos
* **Docker** e **Docker Compose** instalados e ativos.
* **Git** configurado.

### Passos de execução
1. Clone o repositório e acesse a pasta do projeto:
   ```bash
   git clone [https://github.com/Smilia-Mig/deepguide.git](https://github.com/Smilia-Mig/deepguide.git)
   cd deepguide
   ```
2. Crie seu arquivo `.env` a partir do modelo:
   ```bash
   cp .env.example .env
   ```
   *(No PowerShell: `Copy-Item .env.example .env`)*
3. Suba os containers:
   ```bash
   docker compose up -d --build
   ```
4. Acesse a API e o Swagger:
   * Health check: `http://localhost:8000/health`
   * Swagger UI: `http://localhost:8000/docs`

## 3. Como Funciona (Fluxo Principal)

```text
Documento -> Chunking -> Embedding -> Qdrant
```

1. **Documento:** Arquivos de manuais, POPs e políticas são lidos via script (`ingest.py`) ou rota de upload (`POST /admin/upload`), associados a um `tenant_id` e extraídos em `services/extractor.py`.
2. **Chunking:** `services/chunking.py` limpa o texto, separa por seções (blocos *pai*), gera trechos menores (*filhos*) com sobreposição e adiciona um prefixo contextual (documento, área, tipo e seção).
3. **Embedding:** O modelo `paraphrase-multilingual-MiniLM-L12-v2` gera vetores de **384 dimensões** com similaridade por cosseno (`COSINE`).
4. **Qdrant:** Os pontos são salvos na coleção `conhecimento` com `tenant_id` no `payload`. Na busca (`POST /search/`), o filtro obrigatório por `x-tenant-id` impede que dados de uma empresa apareçam para outra.

## 4. Comandos Testados

* Verificar containers:
  ```bash
  docker compose ps
  ```
* Subir ambiente:
  ```bash
  docker compose up -d --build
  ```
* Rodar ingestão da base para o tenant `velotech`:
  ```bash
  docker compose exec backend python ingest.py --pasta /app/docs --tenant velotech
  ```
* Validar saúde da API e busca isolada por `x-tenant-id` em `http://localhost:8000/docs` (`/health` e `/search/`).