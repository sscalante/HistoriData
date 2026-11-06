# Backend Dockerfile para HistoriData
FROM python:3.12-slim

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    tesseract-ocr \
    tesseract-ocr-spa \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# Establecer directorio de trabajo
WORKDIR /app

# Copiar requirements e instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Descargar modelo spaCy
RUN python -m spacy download es_core_news_sm

# Copiar código de la aplicación
COPY . .

# Crear directorios necesarios
RUN mkdir -p data/uploads data/kb_modulos logs

# Exponer puerto
EXPOSE 8000

# Comando de inicio
CMD ["uvicorn", "app.api.server:app", "--host", "0.0.0.0", "--port", "8000"]