#!/bin/bash

# Script de Deploy para Sistema de Processamento de Documentos
# Suporta AWS EKS, Azure AKS e Docker local

set -e

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para log
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Função para mostrar ajuda
show_help() {
    cat << EOF
Sistema de Processamento de Documentos - Script de Deploy

USAGE:
    $0 [OPTIONS] <COMMAND>

COMMANDS:
    build           Build da imagem Docker
    deploy-local    Deploy local com Docker Compose
    deploy-eks      Deploy no AWS EKS
    deploy-aks      Deploy no Azure AKS
    status          Verificar status do deployment
    logs            Visualizar logs
    cleanup         Limpar recursos

OPTIONS:
    -h, --help      Mostrar esta ajuda
    -e, --env       Arquivo de ambiente (.env)
    -n, --namespace Namespace do Kubernetes (padrão: document-processing)
    -r, --region    Região AWS/Azure
    -c, --cluster   Nome do cluster Kubernetes
    -t, --tag       Tag da imagem Docker (padrão: latest)

EXAMPLES:
    $0 build
    $0 deploy-local
    $0 deploy-eks --region us-east-1 --cluster my-cluster
    $0 deploy-aks --region eastus --cluster my-aks-cluster
    $0 status
    $0 logs
    $0 cleanup

EOF
}

# Variáveis padrão
NAMESPACE="document-processing"
TAG="latest"
REGION=""
CLUSTER=""
ENV_FILE=".env"

# Parse de argumentos
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -e|--env)
            ENV_FILE="$2"
            shift 2
            ;;
        -n|--namespace)
            NAMESPACE="$2"
            shift 2
            ;;
        -r|--region)
            REGION="$2"
            shift 2
            ;;
        -c|--cluster)
            CLUSTER="$2"
            shift 2
            ;;
        -t|--tag)
            TAG="$2"
            shift 2
            ;;
        build|deploy-local|deploy-eks|deploy-aks|status|logs|cleanup)
            COMMAND="$1"
            shift
            ;;
        *)
            error "Argumento desconhecido: $1"
            show_help
            exit 1
            ;;
    esac
done

# Verificar se comando foi fornecido
if [[ -z "$COMMAND" ]]; then
    error "Comando é obrigatório"
    show_help
    exit 1
fi

# Verificar se arquivo .env existe
if [[ ! -f "$ENV_FILE" ]]; then
    warning "Arquivo $ENV_FILE não encontrado. Usando env.example como base."
    if [[ -f "env.example" ]]; then
        cp env.example "$ENV_FILE"
        log "Arquivo $ENV_FILE criado a partir de env.example"
        warning "Por favor, edite o arquivo $ENV_FILE com suas configurações antes de continuar."
        exit 1
    else
        error "Arquivo env.example não encontrado"
        exit 1
    fi
fi

# Função para build da imagem
build_image() {
    log "Construindo imagem Docker..."
    
    if [[ ! -f "Dockerfile" ]]; then
        error "Dockerfile não encontrado"
        exit 1
    fi
    
    docker build -t "document-processing:$TAG" .
    success "Imagem construída com sucesso: document-processing:$TAG"
}

# Função para deploy local
deploy_local() {
    log "Iniciando deploy local com Docker Compose..."
    
    if [[ ! -f "docker-compose.yml" ]]; then
        error "docker-compose.yml não encontrado"
        exit 1
    fi
    
    # Parar containers existentes
    docker-compose down 2>/dev/null || true
    
    # Iniciar serviços
    docker-compose up -d
    
    success "Deploy local concluído"
    log "Aplicação disponível em: http://localhost:8501"
    log "Redis disponível em: localhost:6379"
    log "Grafana disponível em: http://localhost:3000 (admin/admin)"
    log "Prometheus disponível em: http://localhost:9090"
}

# Função para deploy no EKS
deploy_eks() {
    log "Iniciando deploy no AWS EKS..."
    
    if [[ -z "$REGION" ]] || [[ -z "$CLUSTER" ]]; then
        error "Região e cluster são obrigatórios para EKS"
        exit 1
    fi
    
    # Verificar se kubectl está configurado
    if ! kubectl cluster-info &>/dev/null; then
        log "Configurando kubectl para cluster EKS..."
        aws eks update-kubeconfig --region "$REGION" --name "$CLUSTER"
    fi
    
    # Build da imagem
    build_image
    
    # Tag para ECR (assumindo que ECR está configurado)
    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    ECR_URI="$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com/document-processing:$TAG"
    
    log "Fazendo push para ECR..."
    docker tag "document-processing:$TAG" "$ECR_URI"
    aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com"
    docker push "$ECR_URI"
    
    # Aplicar manifests
    log "Aplicando manifests do Kubernetes..."
    kubectl apply -f k8s/redis.yaml
    kubectl apply -f k8s/eks-manifest.yaml
    
    # Aguardar deployment
    log "Aguardando deployment..."
    kubectl wait --for=condition=available --timeout=300s deployment/document-processing-app -n "$NAMESPACE"
    
    success "Deploy no EKS concluído"
    log "Verifique o status com: kubectl get pods -n $NAMESPACE"
}

# Função para deploy no AKS
deploy_aks() {
    log "Iniciando deploy no Azure AKS..."
    
    if [[ -z "$REGION" ]] || [[ -z "$CLUSTER" ]]; then
        error "Região e cluster são obrigatórios para AKS"
        exit 1
    fi
    
    # Verificar se kubectl está configurado
    if ! kubectl cluster-info &>/dev/null; then
        log "Configurando kubectl para cluster AKS..."
        az aks get-credentials --resource-group "$CLUSTER-rg" --name "$CLUSTER"
    fi
    
    # Build da imagem
    build_image
    
    # Tag para ACR (assumindo que ACR está configurado)
    ACR_NAME="${CLUSTER}acr"
    ACR_URI="$ACR_NAME.azurecr.io/document-processing:$TAG"
    
    log "Fazendo push para ACR..."
    docker tag "document-processing:$TAG" "$ACR_URI"
    az acr login --name "$ACR_NAME"
    docker push "$ACR_URI"
    
    # Aplicar manifests
    log "Aplicando manifests do Kubernetes..."
    kubectl apply -f k8s/redis.yaml
    kubectl apply -f k8s/aks-manifest.yaml
    
    # Aguardar deployment
    log "Aguardando deployment..."
    kubectl wait --for=condition=available --timeout=300s deployment/document-processing-app -n "$NAMESPACE"
    
    success "Deploy no AKS concluído"
    log "Verifique o status com: kubectl get pods -n $NAMESPACE"
}

# Função para verificar status
check_status() {
    log "Verificando status do deployment..."
    
    if kubectl cluster-info &>/dev/null; then
        log "Status do Kubernetes:"
        kubectl get pods -n "$NAMESPACE" 2>/dev/null || warning "Namespace $NAMESPACE não encontrado"
        kubectl get services -n "$NAMESPACE" 2>/dev/null || warning "Serviços não encontrados"
        kubectl get ingress -n "$NAMESPACE" 2>/dev/null || warning "Ingress não encontrado"
    else
        log "Status do Docker Compose:"
        docker-compose ps 2>/dev/null || warning "Docker Compose não está rodando"
    fi
}

# Função para visualizar logs
view_logs() {
    log "Visualizando logs..."
    
    if kubectl cluster-info &>/dev/null; then
        kubectl logs -f deployment/document-processing-app -n "$NAMESPACE" 2>/dev/null || error "Não foi possível acessar logs do Kubernetes"
    else
        docker-compose logs -f document-processing 2>/dev/null || error "Não foi possível acessar logs do Docker Compose"
    fi
}

# Função para limpeza
cleanup() {
    log "Limpando recursos..."
    
    if kubectl cluster-info &>/dev/null; then
        log "Removendo recursos do Kubernetes..."
        kubectl delete namespace "$NAMESPACE" 2>/dev/null || warning "Namespace $NAMESPACE não encontrado"
    else
        log "Parando Docker Compose..."
        docker-compose down -v 2>/dev/null || warning "Docker Compose não estava rodando"
    fi
    
    log "Removendo imagens Docker..."
    docker rmi "document-processing:$TAG" 2>/dev/null || warning "Imagem não encontrada"
    
    success "Limpeza concluída"
}

# Executar comando
case "$COMMAND" in
    build)
        build_image
        ;;
    deploy-local)
        deploy_local
        ;;
    deploy-eks)
        deploy_eks
        ;;
    deploy-aks)
        deploy_aks
        ;;
    status)
        check_status
        ;;
    logs)
        view_logs
        ;;
    cleanup)
        cleanup
        ;;
    *)
        error "Comando desconhecido: $COMMAND"
        exit 1
        ;;
esac
