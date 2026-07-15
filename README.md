# 🧭 DeepGuide

API Central de Orquestração e Segurança do projeto DeepGuide.

---

## 🚫 Protocolo Git e Regras do Repositório (Urgente & Obrigatório)

Para garantir a integridade do código e evitar conflitos ou perdas de histórico, toda a equipe do POD deve seguir rigorosamente as regras abaixo:

### 1. Proteção Absoluta da Branch `main`
* **É estritamente proibido fazer commits diretos na branch `main`.**
* A `main` representa o código de produção (entregue e testado). 
* Qualquer alteração na `main` deve ser feita exclusivamente através de um **Pull Request (PR)** vindo da branch `develop`.

### 2. O Fluxo de Trabalho (Workflow)
* **`develop`**: É a nossa branch principal de desenvolvimento ("quartel-general"). Todo o trabalho em progresso vive aqui.
* **Branches de Funcionalidade (`feat/` ou `fix/`)**: Para criar algo novo ou corrigir um bug, crie uma ramificação a partir da `develop` (ex: `feat/nome-da-task`). Ao terminar, abra um PR para a `develop`.

### 3. Commits Padronizados (Conventional Commits)
Use mensagens claras e estruturadas para que qualquer pessoa (e o Git) entenda o histórico:
* `feat(backend): ...` (para novas funcionalidades)
* `fix(infra): ...` (para correções de bugs)
* `chore: ...` (tarefas de manutenção, como atualizar o `.gitignore`)

---

## 🗂️ Estrutura do Projeto

* **`backend/`**: Código-fonte da API FastAPI, serviços de IA, segurança e rotas.
* **`database/`**: Configurações e scripts do banco de dados (Postgres/Qdrant).
* **`docker/`**: Arquivos de configuração auxiliares do ambiente Docker.
* **`docs/`**: Documentação de arquitetura, diagramas e relatórios do POD.
* **`frontend/`**: Interface do usuário (site).
* **`tests/`**: Testes automatizados do sistema.

---

## 🚀 Como Executar o Projeto Localmente

*(Seção em desenvolvimento para a próxima Sprint)*

1. Certifique-se de que você tem o Docker instalado.
2. Na raiz do projeto, execute:
   ```bash
   docker compose up --build