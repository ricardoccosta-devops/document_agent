#!/usr/bin/env python3
"""
Script de inicialização do Sistema de Processamento de Documentos
Configura o ambiente e valida dependências
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def check_python_version():
    """Verifica versão do Python"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ é necessário")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]} detectado")


def check_dependencies():
    """Verifica dependências do sistema"""
    dependencies = {
        'docker': 'Docker',
        'kubectl': 'Kubernetes CLI',
        'aws': 'AWS CLI (opcional)',
        'az': 'Azure CLI (opcional)'
    }
    
    missing = []
    for cmd, name in dependencies.items():
        if shutil.which(cmd):
            print(f"✅ {name} encontrado")
        else:
            if cmd in ['aws', 'az']:
                print(f"⚠️  {name} não encontrado (opcional)")
            else:
                print(f"❌ {name} não encontrado")
                missing.append(cmd)
    
    if missing:
        print(f"\nInstale as dependências faltantes: {', '.join(missing)}")
        return False
    return True


def create_directories():
    """Cria diretórios necessários"""
    directories = [
        'uploads',
        'images', 
        'vectordb',
        'logs',
        'ssl'
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Diretório {directory}/ criado")


def setup_environment():
    """Configura arquivo de ambiente"""
    env_file = Path('.env')
    example_file = Path('env.example')
    
    if not env_file.exists():
        if example_file.exists():
            shutil.copy(example_file, env_file)
            print("✅ Arquivo .env criado a partir de env.example")
            print("⚠️  Edite o arquivo .env com suas configurações")
        else:
            print("❌ Arquivo env.example não encontrado")
            return False
    else:
        print("✅ Arquivo .env já existe")
    
    return True


def install_python_dependencies():
    """Instala dependências Python"""
    requirements_file = Path('requirements.txt')
    
    if not requirements_file.exists():
        print("❌ Arquivo requirements.txt não encontrado")
        return False
    
    print("📦 Instalando dependências Python...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True)
        print("✅ Dependências Python instaladas")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        return False


def validate_config():
    """Valida configurações"""
    env_file = Path('.env')
    
    if not env_file.exists():
        print("❌ Arquivo .env não encontrado")
        return False
    
    # Lê variáveis críticas
    required_vars = [
        'DEFAULT_LLM_PROVIDER',
        'UPLOAD_PATH',
        'IMAGES_PATH',
        'VECTORDB_PATH'
    ]
    
    missing_vars = []
    with open(env_file) as f:
        content = f.read()
        for var in required_vars:
            if f"{var}=" not in content:
                missing_vars.append(var)
    
    if missing_vars:
        print(f"⚠️  Variáveis não configuradas: {', '.join(missing_vars)}")
        return False
    
    print("✅ Configurações validadas")
    return True


def show_next_steps():
    """Mostra próximos passos"""
    print("\n" + "="*50)
    print("🚀 SISTEMA CONFIGURADO COM SUCESSO!")
    print("="*50)
    print("\n📋 Próximos passos:")
    print("\n1. Configure suas chaves API no arquivo .env:")
    print("   - OPENAI_API_KEY (para OpenAI)")
    print("   - ANTHROPIC_API_KEY (para Anthropic)")
    print("   - AZURE_OPENAI_API_KEY (para Azure)")
    print("   - AWS_ACCESS_KEY_ID (para AWS Bedrock)")
    print("   - GOOGLE_PROJECT_ID (para Google Vertex)")
    
    print("\n2. Execute a aplicação:")
    print("   Local:     python -m streamlit run app.py")
    print("   Docker:    ./deploy.sh deploy-local")
    print("   EKS:       ./deploy.sh deploy-eks --region us-east-1 --cluster my-cluster")
    print("   AKS:       ./deploy.sh deploy-aks --region eastus --cluster my-aks-cluster")
    
    print("\n3. Acesse a aplicação:")
    print("   http://localhost:8501")
    
    print("\n4. Para monitoramento:")
    print("   Grafana:   http://localhost:3000 (admin/admin)")
    print("   Prometheus: http://localhost:9090")
    
    print("\n📚 Documentação completa: README.md")
    print("🔧 Script de deploy: ./deploy.sh")


def main():
    """Função principal"""
    print("🔧 Inicializando Sistema de Processamento de Documentos...")
    print("="*60)
    
    # Verificações básicas
    check_python_version()
    
    if not check_dependencies():
        print("\n❌ Algumas dependências estão faltando")
        print("Continue apenas se você planeja usar Docker")
    
    # Setup do ambiente
    create_directories()
    
    if not setup_environment():
        sys.exit(1)
    
    # Instalação de dependências Python
    if not install_python_dependencies():
        print("⚠️  Falha na instalação de dependências Python")
        print("Execute manualmente: pip install -r requirements.txt")
    
    # Validação de configuração
    validate_config()
    
    # Próximos passos
    show_next_steps()


if __name__ == "__main__":
    main()
