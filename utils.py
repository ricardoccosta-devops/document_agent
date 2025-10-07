### ====================================
### Importações e Globais
### ====================================
from pathlib import Path
import os
import re
import tiktoken
from pdf2image import convert_from_path
from config.settings import settings


# Mantém compatibilidade com código legado
PASTA_RAIZ = Path(__file__).parent
PASTA_IMAGENS_DEBUG = Path(__file__).parent / "imagens_debug"
PASTA_IMAGENS = Path(settings.images_path)
PASTA_VECTORDB = Path(settings.vectordb_path)
PASTA_ARQUIVOS = Path(settings.upload_path)
PASTA_RESPOSTAS = Path(__file__).parent / "respostas"
PASTA_AVALIACAO = Path(__file__).parent / "avaliacao"
PASTA_DOWNLOAD = r"C:\Users\Public"

# Cria diretórios se não existirem
for path in [PASTA_IMAGENS, PASTA_ARQUIVOS, PASTA_RESPOSTAS, PASTA_AVALIACAO, PASTA_VECTORDB]:
    path.mkdir(parents=True, exist_ok=True)


### ====================================
### Funções front
### ====================================
def convert_pdf_to_images(pdf_path):
    """Função legada para compatibilidade"""
    img_path = os.path.join(
        "files_images", os.path.basename(pdf_path).strip(".pdf") + "_images"
    )
    if not os.path.exists(img_path):
        os.makedirs(img_path)
    images = convert_from_path(
        pdf_path=pdf_path,
        # poppler_path=r"C:\Release-24.02.0-0\poppler-24.02.0\Library\bin",
    )
    for i in range(len(images)):
        images[i].save(os.path.join(img_path, "page" + str(i) + ".jpg"), "JPEG")
    return img_path


### ====================================
### Funções auxiliares
### ====================================
def normalize_filename(filename):
    """Normaliza nome do arquivo removendo caracteres especiais"""
    from unidecode import unidecode
    
    # Mapeamento de caracteres acentuados para não acentuados
    substitutions = {
        "á": "a", "à": "a", "ã": "a", "â": "a", "ä": "a",
        "é": "e", "è": "e", "ê": "e", "ë": "e",
        "í": "i", "ì": "i", "î": "i", "ï": "i",
        "ó": "o", "ò": "o", "õ": "o", "ô": "o", "ö": "o",
        "ú": "u", "ù": "u", "û": "u", "ü": "u",
        "ç": "c",
        "Á": "A", "À": "A", "Ã": "A", "Â": "A", "Ä": "A",
        "É": "E", "È": "E", "Ê": "E", "Ë": "E",
        "Í": "I", "Ì": "I", "Î": "I", "Ï": "I",
        "Ó": "O", "Ò": "O", "Õ": "O", "Ô": "O", "Ö": "O",
        "Ú": "U", "Ù": "U", "Û": "U", "Ü": "U",
        "Ç": "C",
    }

    # Substitui caracteres especiais conforme o dicionário
    normalized_filename = "".join(substitutions.get(c, c) for c in filename)

    # Remove caracteres não-ASCII
    ascii_filename = normalized_filename.encode("ASCII", "ignore").decode("ASCII")

    # Substitui espaços por underscores
    safe_filename = ascii_filename.replace(" ", "_")

    return safe_filename


def num_tokens_from_string(string: str, encoding_name: str) -> int:
    """Returns the number of tokens in a text string."""
    encoding = tiktoken.get_encoding(encoding_name)
    num_tokens = len(encoding.encode(string))
    return num_tokens


def initialize_session_state():
    """Inicializa estado da sessão do Streamlit"""
    import streamlit as st
    
    if "file_name" not in st.session_state:
        st.session_state["file_name"] = None

    if "status_vetorizacao" not in st.session_state:
        st.session_state["status_vetorizacao"] = False

    if "clear_respostas" not in st.session_state:
        st.session_state["clear_respostas"] = False

    if "data_processamento" not in st.session_state:
        st.session_state["data_processamento"] = None

    if "hora_processamento" not in st.session_state:
        st.session_state["hora_processamento"] = None

    if "tempo_ia" not in st.session_state:
        st.session_state["tempo_ia"] = 0

    if "tempo_vetorizacao" not in st.session_state:
        st.session_state["tempo_vetorizacao"] = 0

    if "pdf_store" not in st.session_state:
        st.session_state["pdf_store"] = True

    if "id_unico" not in st.session_state:
        st.session_state["id_unico"] = True


def clear_respostas():
    """Limpa respostas da sessão"""
    import streamlit as st
    
    st.session_state["clear_respostas"] = True
    st.session_state["data_processamento"] = None
    st.session_state["hora_processamento"] = None
    st.session_state["tempo_ia"] = None
    st.session_state["answer_downloads"] = False


def zera_vetorizacao():
    """Zera estado de vetorização"""
    import streamlit as st
    
    st.session_state["status_vetorizacao"] = False
    st.session_state["clear_respostas"] = True
    st.session_state["data_processamento"] = None
    st.session_state["hora_processamento"] = None
    st.session_state["tempo_ia"] = None
    st.session_state["answer_downloads"] = False


def write_stream(stream):
    """Escreve stream de texto"""
    import streamlit as st
    import time
    
    result = ""
    container = st.empty()
    for chunk in stream:
        result += chunk
        container.markdown(
            f'<p class="font-stream">{result}</p>', unsafe_allow_html=True
        )


def get_stream(texto):
    """Gera stream de texto"""
    import time
    
    for word in texto.split(" "):
        yield word + " "
        time.sleep(0.01)
