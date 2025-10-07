# Sistema de Processamento de Documentos - Documentação Técnica

## Visão Geral

O Sistema de Processamento de Documentos é uma aplicação modularizada de alta performance desenvolvida em Python com Streamlit, projetada para processar documentos PDF usando múltiplos provedores de Large Language Models (LLMs). O sistema oferece uma arquitetura flexível que permite fácil integração com diferentes provedores de cloud e suporte completo para deployment em ambientes Kubernetes (EKS/AKS).

## Arquitetura

### Componentes Principais

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Core System   │    │   LLM Providers │
│   (Streamlit)   │◄──►│   (Python)      │◄──►│   (Modular)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   File Upload   │    │   Cache Layer   │    │   Cloud Storage │
│   & Processing  │    │   (Redis)       │    │   (Optional)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Estrutura de Diretórios

```
document_processing/
├── app.py                     # Aplicação principal Streamlit
├── main.py                    # Versão legada (compatibilidade)
├── utils.py                   # Utilitários e funções auxiliares
├── requirements.txt           # Dependências Python
├── Dockerfile                 # Container otimizado
├── env.example               # Exemplo de configuração
├── config/
│   └── settings.py           # Configurações centralizadas
├── core/
│   ├── cache.py             # Sistema de cache
│   ├── llm_providers.py     # Provedores LLM modulares
│   └── file_processor.py     # Processamento de arquivos
└── k8s/
    ├── eks-manifest.yaml     # Manifestos para AWS EKS
    ├── aks-manifest.yaml     # Manifestos para Azure AKS
    └── redis.yaml            # Configuração Redis
```

## Provedores LLM Suportados

### 1. OpenAI
- **Modelos**: GPT-4o, GPT-4, GPT-3.5-turbo
- **Suporte a Imagens**: ✅
- **Configuração**: Via API Key

### 2. Anthropic Claude
- **Modelos**: Claude-3-Opus, Claude-3-Sonnet, Claude-3-Haiku
- **Suporte a Imagens**: ✅
- **Configuração**: Via API Key

### 3. Azure OpenAI
- **Modelos**: GPT-4o, GPT-4, GPT-3.5-turbo
- **Suporte a Imagens**: ✅
- **Configuração**: Via Endpoint + API Key

### 4. AWS Bedrock
- **Modelos**: Claude-3-Opus, Claude-3-Sonnet, Claude-3-Haiku
- **Suporte a Imagens**: ✅
- **Configuração**: Via AWS Credentials

### 5. Google Vertex AI
- **Modelos**: Gemini-1.5-Pro, Gemini-1.5-Flash
- **Suporte a Imagens**: ✅
- **Configuração**: Via Service Account

### 6. Ollama (Local)
- **Modelos**: Llama3, Mistral, CodeLlama
- **Suporte a Imagens**: ✅ (depende do modelo)
- **Configuração**: Via URL local

## Configuração

### Variáveis de Ambiente

#### Configurações Gerais
```bash
APP_NAME=Document Processing System
DEBUG=false
LOG_LEVEL=INFO
UPLOAD_PATH=/app/uploads
IMAGES_PATH=/app/images
VECTORDB_PATH=/app/vectordb
MAX_FILE_SIZE_MB=50
ALLOWED_EXTENSIONS=["pdf", "png", "jpg", "jpeg"]
DEFAULT_LLM_PROVIDER=openai
```

#### Configurações de Performance
```bash
ENABLE_CACHE=true
CACHE_TTL_SECONDS=3600
MAX_WORKERS=4
BATCH_SIZE=10
TIMEOUT_SECONDS=300
```

#### Configurações de Cloud
```bash
CLOUD_PROVIDER=aws  # aws, azure, gcp, local
STREAMLIT_PORT=8501
STREAMLIT_HOST=0.0.0.0
```

### Configuração por Provedor

#### OpenAI
```bash
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
OPENAI_TEMPERATURE=0.1
OPENAI_MAX_TOKENS=4000
```

#### Anthropic
```bash
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-opus-20240229
ANTHROPIC_TEMPERATURE=0.1
ANTHROPIC_MAX_TOKENS=4000
```

#### Azure OpenAI
```bash
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=your-deployment-name
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_MODEL=gpt-4o
```

#### AWS Bedrock
```bash
AWS_REGION=us-east-1
AWS_BEDROCK_MODEL_ID=anthropic.claude-3-opus-20240229-v1:0
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
```

#### Google Vertex AI
```bash
GOOGLE_PROJECT_ID=your-project-id
GOOGLE_LOCATION=us-central1
GOOGLE_MODEL=gemini-1.5-pro
GOOGLE_CREDENTIALS_PATH=/path/to/credentials.json
```

#### Ollama
```bash
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3
OLLAMA_TEMPERATURE=0.1
```

## Deployment

### Docker Local

1. **Clone o repositório**
```bash
git clone <repository-url>
cd document_processing
```

2. **Configure as variáveis de ambiente**
```bash
cp env.example .env
# Edite o arquivo .env com suas configurações
```

3. **Build da imagem**
```bash
docker build -t document-processing:latest .
```

4. **Execute o container**
```bash
docker run -p 8501:8501 --env-file .env document-processing:latest
```

### AWS EKS

1. **Configure o kubectl para seu cluster EKS**
```bash
aws eks update-kubeconfig --region us-east-1 --name your-cluster-name
```

2. **Aplique os manifests**
```bash
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/eks-manifest.yaml
```

3. **Verifique o deployment**
```bash
kubectl get pods -n document-processing
kubectl get services -n document-processing
```

### Azure AKS

1. **Configure o kubectl para seu cluster AKS**
```bash
az aks get-credentials --resource-group myResourceGroup --name myAKSCluster
```

2. **Aplique os manifests**
```bash
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/aks-manifest.yaml
```

3. **Verifique o deployment**
```bash
kubectl get pods -n document-processing
kubectl get services -n document-processing
```

## Funcionalidades

### Processamento de Documentos

1. **Upload de Arquivos**
   - Suporte a PDF, PNG, JPG, JPEG
   - Validação de tamanho e formato
   - Normalização de nomes de arquivos

2. **Conversão PDF para Imagens**
   - Conversão usando pdf2image
   - Fallback com PyMuPDF
   - Otimização automática de imagens

3. **Processamento com LLM**
   - Suporte a múltiplos provedores
   - Cache inteligente de resultados
   - Processamento em lote

### Interface de Usuário

1. **Upload de Documentos**
   - Drag & drop de arquivos
   - Upload via caminho local
   - Validação em tempo real

2. **Configuração de Provedores**
   - Seleção dinâmica de LLM
   - Informações do modelo
   - Configurações avançadas

3. **Processamento de Perguntas**
   - Interface intuitiva
   - Processamento em lote
   - Barra de progresso

4. **Download de Resultados**
   - Formato JSON
   - Formato TXT
   - Formato CSV

### Sistema de Cache

1. **Cache Redis**
   - Armazenamento distribuído
   - TTL configurável
   - Fallback para memória

2. **Cache em Memória**
   - Para ambientes sem Redis
   - Limpeza automática
   - Otimização de memória

## Monitoramento e Logs

### Health Checks

O sistema inclui health checks configurados:
- **Liveness Probe**: Verifica se a aplicação está funcionando
- **Readiness Probe**: Verifica se está pronta para receber tráfego

### Métricas

- **CPU**: Utilização de processamento
- **Memória**: Uso de RAM
- **Cache**: Hit rate e performance
- **LLM**: Tempo de resposta e tokens

### Logs

- **Estruturados**: Formato JSON
- **Níveis**: DEBUG, INFO, WARNING, ERROR
- **Rotação**: Automática por tamanho/tempo

## Segurança

### Container Security

1. **Usuário não-root**: Execução com usuário limitado
2. **Imagem minimalista**: Base Alpine/Debian slim
3. **Dependências atualizadas**: Versões mais recentes
4. **Scan de vulnerabilidades**: Integração com ferramentas

### Secrets Management

1. **Kubernetes Secrets**: Para chaves API
2. **ConfigMaps**: Para configurações não-sensíveis
3. **Rotação automática**: Suporte a rotação de credenciais

### Network Security

1. **TLS/SSL**: Comunicação criptografada
2. **Ingress**: Controle de acesso externo
3. **Network Policies**: Isolamento de rede

## Performance

### Otimizações

1. **Cache Inteligente**
   - Cache de conversões PDF
   - Cache de respostas LLM
   - Invalidação automática

2. **Processamento Assíncrono**
   - Upload paralelo
   - Processamento em lote
   - Pool de workers

3. **Otimização de Imagens**
   - Redimensionamento automático
   - Compressão inteligente
   - Formato otimizado

### Escalabilidade

1. **Horizontal Pod Autoscaler**
   - Escala baseada em CPU/Memória
   - Configuração flexível
   - Métricas customizadas

2. **Load Balancing**
   - Distribuição de carga
   - Health checks
   - Failover automático

## Troubleshooting

### Problemas Comuns

1. **Erro de Conexão LLM**
   - Verificar API keys
   - Verificar conectividade de rede
   - Verificar limites de rate

2. **Problemas de Memória**
   - Ajustar limites de recursos
   - Otimizar cache
   - Reduzir batch size

3. **Problemas de Performance**
   - Habilitar cache Redis
   - Ajustar número de workers
   - Otimizar imagens

### Logs de Debug

```bash
# Kubernetes
kubectl logs -f deployment/document-processing-app -n document-processing

# Docker
docker logs -f <container-id>
```

## Contribuição

### Desenvolvimento Local

1. **Setup do ambiente**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. **Executar aplicação**
```bash
streamlit run app.py
```

3. **Testes**
```bash
pytest tests/
```

### Adicionando Novos Provedores

1. **Criar classe do provedor**
```python
class NovoProvedor(BaseLLMProvider):
    def create_llm(self):
        # Implementar criação do LLM
        pass
    
    def process_images(self, images, prompt):
        # Implementar processamento
        pass
```

2. **Registrar no factory**
```python
LLMProviderFactory.register_provider("novo_provedor", NovoProvedor)
```

3. **Adicionar configurações**
```python
# Em settings.py
class LLMProvider(str, Enum):
    NOVO_PROVEDOR = "novo_provedor"
```

## Licença

Este projeto está licenciado sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.

## Suporte

Para suporte técnico ou dúvidas:
- **Email**: suporte@document-processing.com
- **Issues**: GitHub Issues
- **Documentação**: Wiki do projeto