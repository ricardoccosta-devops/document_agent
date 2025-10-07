# 🚀 Sistema de Processamento de Documentos - Guia Rápido

## ✅ O que foi criado

### 📁 Estrutura Modular
- **`app.py`** - Nova aplicação Streamlit modularizada
- **`config/settings.py`** - Configurações centralizadas
- **`core/`** - Módulos principais (cache, LLM providers, file processor)
- **`utils.py`** - Utilitários atualizados

### 🔧 Provedores LLM Suportados
- ✅ **OpenAI** (GPT-4o, GPT-4, GPT-3.5)
- ✅ **Anthropic** (Claude-3-Opus, Sonnet, Haiku)
- ✅ **Azure OpenAI** (GPT-4o, GPT-4)
- ✅ **AWS Bedrock** (Claude-3-Opus, Sonnet, Haiku)
- ✅ **Google Vertex AI** (Gemini-1.5-Pro, Flash)
- ✅ **Ollama** (Llama3, Mistral, CodeLlama)

### 🐳 Deployment
- **Docker Compose** - Para desenvolvimento local
- **Kubernetes EKS** - Para AWS
- **Kubernetes AKS** - Para Azure
- **Helm Charts** - Para deployment avançado
- **GitHub Actions** - CI/CD pipeline

### 📊 Monitoramento
- **Prometheus** - Métricas
- **Grafana** - Dashboards
- **Redis** - Cache distribuído
- **Nginx** - Proxy reverso

## 🚀 Como usar

### 1. Setup Inicial
```bash
# Execute o script de setup
python setup.py

# Ou configure manualmente
cp env.example .env
# Edite o arquivo .env com suas chaves API
```

### 2. Execução Local
```bash
# Opção 1: Python direto
streamlit run app.py

# Opção 2: Docker Compose
./deploy.sh deploy-local

# Opção 3: Docker simples
docker build -t document-processing .
docker run -p 8501:8501 --env-file .env document-processing
```

### 3. Deploy em Produção

#### AWS EKS
```bash
./deploy.sh deploy-eks --region us-east-1 --cluster my-cluster
```

#### Azure AKS
```bash
./deploy.sh deploy-aks --region eastus --cluster my-aks-cluster
```

#### Helm (Avançado)
```bash
helm install document-processing ./helm/document-processing
```

## 🔑 Configuração de Chaves API

### OpenAI
```bash
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
```

### Anthropic
```bash
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-opus-20240229
```

### Azure OpenAI
```bash
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=your-deployment-name
```

### AWS Bedrock
```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
```

### Google Vertex AI
```bash
GOOGLE_PROJECT_ID=your-project-id
GOOGLE_CREDENTIALS_PATH=/path/to/credentials.json
```

## 📋 Funcionalidades

### ✨ Interface Melhorada
- Upload de arquivos via drag & drop
- Upload via caminho local
- Seleção dinâmica de provedor LLM
- Processamento em lote
- Download em múltiplos formatos (JSON, TXT, CSV)

### ⚡ Performance
- Cache inteligente com Redis
- Otimização automática de imagens
- Processamento assíncrono
- Pool de workers configurável

### 🔒 Segurança
- Container não-root
- Secrets management
- Network policies
- TLS/SSL suportado

### 📊 Monitoramento
- Health checks
- Métricas Prometheus
- Logs estruturados
- Auto-scaling

## 🆚 Diferenças da Versão Original

| Aspecto | Versão Original | Nova Versão |
|---------|----------------|-------------|
| **Provedores LLM** | Apenas OpenAI | 6 provedores |
| **Arquitetura** | Monolítica | Modular |
| **Cache** | Sem cache | Redis + memória |
| **Deployment** | Docker básico | K8s + Helm |
| **Configuração** | Hardcoded | Variáveis ambiente |
| **Monitoramento** | Básico | Prometheus + Grafana |
| **Segurança** | Básica | Enterprise-grade |
| **Escalabilidade** | Limitada | Auto-scaling |

## 🎯 Próximos Passos

1. **Configure suas chaves API** no arquivo `.env`
2. **Teste localmente** com `streamlit run app.py`
3. **Deploy em produção** usando os scripts fornecidos
4. **Configure monitoramento** com Prometheus/Grafana
5. **Personalize** conforme suas necessidades

## 📚 Documentação Completa

- **README.md** - Documentação técnica completa
- **k8s/** - Manifests Kubernetes
- **helm/** - Charts Helm
- **.github/workflows/** - CI/CD pipeline

## 🆘 Suporte

- **Issues**: GitHub Issues
- **Documentação**: README.md
- **Scripts**: `./deploy.sh --help`

---

**🎉 Sistema totalmente modularizado e pronto para produção!**
