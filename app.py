"""
Sistema de Processamento de Documentos - Versão Modularizada
"""
import streamlit as st
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any
import json

# Imports locais
from config.settings import settings, LLMProvider
from core.llm_providers import LLMManager
from core.file_processor import file_upload_manager
from core.cache import cache_manager
from utils import initialize_session_state, normalize_filename


class DocumentProcessingApp:
    """Aplicação principal de processamento de documentos"""
    
    def __init__(self):
        self.llm_manager = LLMManager(settings.default_llm_provider)
        self.initialize_session()
    
    def initialize_session(self):
        """Inicializa estado da sessão"""
        initialize_session_state()
        
        # Novos estados para a versão modularizada
        if "selected_provider" not in st.session_state:
            st.session_state["selected_provider"] = settings.default_llm_provider
        
        if "processing_results" not in st.session_state:
            st.session_state["processing_results"] = []
        
        if "file_processing_info" not in st.session_state:
            st.session_state["file_processing_info"] = None
    
    def render_header(self):
        """Renderiza cabeçalho da aplicação"""
        st.set_page_config(
            page_title=settings.app_name,
            page_icon="📄",
            layout="wide",
            initial_sidebar_state="expanded",
        )
        
        st.title("📄 Sistema de Processamento de Documentos")
        st.markdown("---")
    
    def render_sidebar(self):
        """Renderiza barra lateral com configurações"""
        with st.sidebar:
            st.header("⚙️ Configurações")
            
            # Seleção de provedor LLM
            available_providers = self.llm_manager.list_available_providers()
            provider_options = {}
            
            for provider_info in available_providers:
                if provider_info.get("available", True):
                    provider_enum = provider_info.get("provider_enum")
                    if provider_enum:
                        provider_options[provider_info["provider"]] = provider_enum
            
            selected_provider_name = st.selectbox(
                "Provedor LLM:",
                options=list(provider_options.keys()),
                index=list(provider_options.keys()).index(
                    st.session_state.get("selected_provider", settings.default_llm_provider).value
                ) if st.session_state.get("selected_provider") in provider_options.values() else 0
            )
            
            st.session_state["selected_provider"] = provider_options[selected_provider_name]
            
            # Informações do provedor selecionado
            provider_info = next(
                (p for p in available_providers if p.get("provider_enum") == st.session_state["selected_provider"]),
                {}
            )
            
            if provider_info:
                st.info(f"""
                **Modelo:** {provider_info.get('model', 'N/A')}
                **Suporte a Imagens:** {'✅' if provider_info.get('supports_images') else '❌'}
                **Max Tokens:** {provider_info.get('max_tokens', 'N/A')}
                """)
            
            st.markdown("---")
            
            # Configurações de cache
            st.subheader("🗄️ Cache")
            if st.button("Limpar Cache"):
                cache_manager.clear()
                st.success("Cache limpo!")
            
            cache_status = "Ativo" if settings.enable_cache else "Inativo"
            st.info(f"Status do Cache: {cache_status}")
            
            st.markdown("---")
            
            # Informações do sistema
            st.subheader("ℹ️ Sistema")
            st.info(f"""
            **Versão:** 2.0 Modularizada
            **Ambiente:** {'Desenvolvimento' if settings.debug else 'Produção'}
            **Max Workers:** {settings.max_workers}
            **Timeout:** {settings.timeout_seconds}s
            """)
    
    def render_file_upload(self):
        """Renderiza seção de upload de arquivos"""
        st.subheader("📁 Upload de Documentos")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_file = st.file_uploader(
                "Selecione um arquivo PDF:",
                type=["pdf"],
                help=f"Tamanho máximo: {settings.max_file_size_mb}MB"
            )
        
        with col2:
            st.markdown("**Ou use um arquivo local:**")
            local_file_path = st.text_input(
                "Caminho do arquivo:",
                placeholder="/path/to/file.pdf"
            )
            use_local_file = st.button("Processar Arquivo Local")
        
        # Processa arquivo enviado
        if uploaded_file is not None:
            with st.spinner("Processando arquivo..."):
                result = file_upload_manager.handle_file_upload(uploaded_file)
                
                if result["success"]:
                    st.session_state["file_processing_info"] = result
                    st.success(f"✅ Arquivo processado: {result['file_info']['filename']}")
                    
                    # Mostra informações do arquivo
                    with st.expander("📊 Informações do Arquivo"):
                        st.json(result["file_info"])
                    
                    if result.get("warnings"):
                        for warning in result["warnings"]:
                            st.warning(f"⚠️ {warning}")
                
                else:
                    st.error(f"❌ Erro: {result['error']}")
        
        # Processa arquivo local
        elif use_local_file and local_file_path:
            with st.spinner("Processando arquivo local..."):
                result = file_upload_manager.get_file_from_path(local_file_path)
                
                if result["success"]:
                    st.session_state["file_processing_info"] = result
                    st.success(f"✅ Arquivo processado: {result['file_info']['filename']}")
                    
                    with st.expander("📊 Informações do Arquivo"):
                        st.json(result["file_info"])
                
                else:
                    st.error(f"❌ Erro: {result['error']}")
    
    def render_questions_section(self):
        """Renderiza seção de perguntas"""
        if not st.session_state.get("file_processing_info"):
            st.info("📄 Faça upload de um arquivo primeiro para continuar.")
            return
        
        st.subheader("❓ Perguntas para IA")
        
        # Campo de perguntas
        questions_text = st.text_area(
            "Digite suas perguntas (uma por linha):",
            height=150,
            placeholder="Exemplo:\nQual o nome da empresa?\nQual o CNPJ da empresa?\nQual o valor total do documento?",
            help="Cada linha será tratada como uma pergunta separada."
        )
        
        if not questions_text.strip():
            st.info("Digite pelo menos uma pergunta.")
            return
        
        questions = [q.strip() for q in questions_text.splitlines() if q.strip()]
        
        # Configurações avançadas
        with st.expander("⚙️ Configurações Avançadas"):
            col1, col2 = st.columns(2)
            
            with col1:
                batch_processing = st.checkbox("Processamento em Lote", value=True)
                show_tokens = st.checkbox("Mostrar Contagem de Tokens", value=False)
            
            with col2:
                optimize_images = st.checkbox("Otimizar Imagens", value=True)
                max_image_width = st.number_input("Largura Máxima da Imagem", value=1920, min_value=800, max_value=4000)
        
        # Botão de processamento
        process_button = st.button("🚀 Processar Perguntas", type="primary")
        
        if process_button:
            self.process_questions(questions, {
                "batch_processing": batch_processing,
                "show_tokens": show_tokens,
                "optimize_images": optimize_images,
                "max_image_width": max_image_width
            })
    
    def process_questions(self, questions: List[str], options: Dict[str, Any]):
        """Processa perguntas usando o LLM selecionado"""
        file_info = st.session_state["file_processing_info"]
        provider = st.session_state["selected_provider"]
        
        # Prepara imagens
        images = file_info["encoded_images"]
        
        if options["optimize_images"]:
            from core.file_processor import FileProcessor
            processor = FileProcessor()
            optimized_paths = processor.optimize_images(
                file_info["image_paths"], 
                options["max_image_width"]
            )
            images = processor.encode_images_to_base64(optimized_paths)
        
        # Container para resultados
        results_container = st.container()
        
        with results_container:
            st.subheader("📋 Resultados")
            
            # Processa perguntas
            start_time = time.time()
            processing_results = []
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, question in enumerate(questions):
                status_text.text(f"Processando pergunta {i+1}/{len(questions)}: {question[:50]}...")
                
                try:
                    # Processa pergunta
                    response = self.llm_manager.process_document(
                        images=images,
                        prompt=question,
                        provider=provider
                    )
                    
                    # Limpa resposta
                    cleaned_response = response.replace("```json\n", "").replace("\n```", "")
                    
                    result = {
                        "question": question,
                        "answer": cleaned_response,
                        "provider": provider.value,
                        "timestamp": datetime.now().isoformat(),
                        "processing_time": time.time() - start_time
                    }
                    
                    processing_results.append(result)
                    
                    # Mostra resultado
                    with st.expander(f"❓ {question[:50]}...", expanded=True):
                        st.markdown(f"**Resposta:** {cleaned_response}")
                        
                        if options["show_tokens"]:
                            from utils import num_tokens_from_string
                            tokens = num_tokens_from_string(cleaned_response, "cl100k_base")
                            st.caption(f"Tokens: {tokens}")
                        
                        st.markdown("---")
                
                except Exception as e:
                    st.error(f"Erro ao processar pergunta '{question}': {str(e)}")
                
                # Atualiza progresso
                progress_bar.progress((i + 1) / len(questions))
            
            # Finaliza processamento
            total_time = time.time() - start_time
            status_text.text(f"✅ Processamento concluído em {total_time:.2f} segundos")
            
            # Armazena resultados
            st.session_state["processing_results"] = processing_results
            
            # Botão de download dos resultados
            if processing_results:
                self.render_download_section(processing_results)
    
    def render_download_section(self, results: List[Dict[str, Any]]):
        """Renderiza seção de download dos resultados"""
        st.subheader("💾 Download dos Resultados")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Download JSON
            json_data = json.dumps(results, indent=2, ensure_ascii=False)
            st.download_button(
                label="📄 Download JSON",
                data=json_data,
                file_name=f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        with col2:
            # Download TXT
            txt_data = "\n\n".join([
                f"Pergunta: {r['question']}\nResposta: {r['answer']}"
                for r in results
            ])
            st.download_button(
                label="📝 Download TXT",
                data=txt_data,
                file_name=f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
        
        with col3:
            # Download CSV
            import pandas as pd
            df = pd.DataFrame(results)
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="📊 Download CSV",
                data=csv_data,
                file_name=f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    def render_history(self):
        """Renderiza histórico de processamentos"""
        if not st.session_state.get("processing_results"):
            return
        
        st.subheader("📚 Histórico de Processamentos")
        
        results = st.session_state["processing_results"]
        
        # Estatísticas
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total de Perguntas", len(results))
        
        with col2:
            avg_time = sum(r.get("processing_time", 0) for r in results) / len(results)
            st.metric("Tempo Médio", f"{avg_time:.2f}s")
        
        with col3:
            provider = results[0].get("provider", "N/A") if results else "N/A"
            st.metric("Provedor", provider)
        
        with col4:
            timestamp = results[0].get("timestamp", "N/A") if results else "N/A"
            st.metric("Último Processamento", timestamp[:10] if timestamp != "N/A" else "N/A")
    
    def run(self):
        """Executa a aplicação"""
        self.render_header()
        self.render_sidebar()
        
        # Layout principal
        tab1, tab2, tab3 = st.tabs(["📁 Upload", "❓ Perguntas", "📚 Histórico"])
        
        with tab1:
            self.render_file_upload()
        
        with tab2:
            self.render_questions_section()
        
        with tab3:
            self.render_history()


def main():
    """Função principal"""
    app = DocumentProcessingApp()
    app.run()


if __name__ == "__main__":
    main()
