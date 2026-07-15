# 1. Usa uma imagem oficial leve do Python
FROM python:3.10-slim

# 2. Define o diretório de trabalho dentro do contêiner
WORKDIR /app

# 3. Copia o arquivo de dependências da raiz para o contêiner
# (Subimos um nível com '../' porque o requirements.txt está na raiz)
COPY ../requirements.txt .

# 4. Instala as dependências sem salvar cache para manter a imagem leve
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copia todo o conteúdo da pasta backend local para a pasta /app do contêiner
COPY . .

# 6. Expõe a porta que o FastAPI vai rodar
EXPOSE 8000

# 7. Comando para iniciar o servidor Uvicorn dentro do contêiner
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]