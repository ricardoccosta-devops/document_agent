# Multi-stage build para otimização
FROM python:3.11-slim as base

# Instala dependências do sistema
RUN apt-get update && apt-get install -y \
    # Poppler para conversão PDF
    poppler-utils \
    # Tesseract para OCR
    tesseract-ocr \
    tesseract-ocr-por \
    libtesseract-dev \
    # OpenCV dependencies
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    # Build tools
    build-essential \
    gcc \
    g++ \
    # Cleanup
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Cria usuário não-root para segurança
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Define diretório de trabalho
WORKDIR /app

# Copia requirements primeiro para aproveitar cache do Docker
COPY requirements.txt .

# Instala dependências Python
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copia código da aplicação
COPY . .

# Cria diretórios necessários
RUN mkdir -p /app/uploads /app/images /app/vectordb /app/logs \
    && chown -R appuser:appuser /app

# Muda para usuário não-root
USER appuser

# Expõe porta
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Comando de inicialização
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true", "--server.enableCORS=false", "--server.enableXsrfProtection=false"]

# Stage para desenvolvimento
FROM base as development

# Instala ferramentas de desenvolvimento
USER root
RUN pip install --no-cache-dir \
    jupyter \
    ipython \
    debugpy \
    pytest-cov \
    black \
    flake8

USER appuser

# Stage para produção
FROM base as production

# Configurações de produção
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_SERVER_ENABLE_CORS=false
ENV STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=false

# Otimizações de performance
ENV PYTHONOPTIMIZE=1
ENV MALLOC_ARENA_MAX=2

# Labels para metadados
LABEL maintainer="Document Processing Team"
LABEL version="2.0"
LABEL description="Sistema modular de processamento de documentos com múltiplos provedores LLM"