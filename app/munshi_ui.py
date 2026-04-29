"""
Munshi - The Web Interface
A Streamlit UI for chartered accountants to chat with their documents.
"""

import streamlit as st
from pathlib import Path
import time
import shutil

import pypdf
from pdf2image import convert_from_path
import pytesseract

from llama_index.core import VectorStoreIndex, Document, Settings, StorageContext
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.openai_like import OpenAILike
from qdrant_client import QdrantClient

COLLECTION_NAME = "munshi_sharma_associates"
LLM_BASE_URL = "http://localhost:8000/v1"
DATA_BASE = Path(r"C:\Munshi\data\sharma_associates")
FIRM_NAME = "Sharma & Associates"
POPPLER_PATH = r"C:\Munshi\poppler\poppler-25.12.0\Library\bin"
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
MIN_TEXT_CHARS_FOR_TEXT_PDF = 100

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

st.set_page_config(
    page_title="Munshi",
    page_icon="📒",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* Hide Deploy button specifically */
    [data-testid="stAppDeployButton"] { display: none !important; }
    .stAppDeployButton { display: none !important; }
    button[kind="headerNoPadding"]:has(div:contains("Deploy")) { display: none !important; }
    
    /* Hide 3-dot menu */
    [data-testid="stMainMenu"] { display: none !important; }
    
    /* Hide status widget */
    div[data-testid="stStatusWidget"] { display: none !important; }
    
    /* Make header transparent but keep sidebar arrow visible */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: auto !important;
    }
    [data-testid="stHeader"] > div:first-child {
        background: transparent !important;
    }
    
    /* Force sidebar collapse arrow to always show */
    [data-testid="stSidebarCollapsedControl"] {
        display: flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        z-index: 999999 !important;
    }
    
    .stApp {
        background-color: #fafaf7;
    }
    .main-header {
        background: linear-gradient(135deg, #1e3a5f 0%, #2d5282 100%);
        padding: 1.5rem 2rem;
        border-radius: 8px;
        color: white;
        margin-bottom: 1rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 600;
    }
    .main-header p {
        margin: 0.3rem 0 0 0;
        opacity: 0.9;
        font-size: 0.95rem;
    }
    .source-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 3px solid #2d5282;
        padding: 0.6rem 0.9rem;
        margin: 0.3rem 0;
        border-radius: 4px;
        font-size: 0.85rem;
    }
    .source-meta {
        color: #64748b;
        font-size: 0.75rem;
        margin-top: 0.2rem;
    }
    .ocr-tag {
        background: #fef3c7;
        color: #92400e;
        padding: 0.1rem 0.4rem;
        border-radius: 3px;
        font-size: 0.7rem;
        font-weight: 500;
    }
    .text-tag {
        background: #dbeafe;
        color: #1e40af;
        padding: 0.1rem 0.4rem;
        border-radius: 3px;
        font-size: 0.7rem;
        font-weight: 500;
    }
    div[data-testid="stSidebar"] {
        background-color: #f1f5f9;
    }
    .stat-row {
        display: flex;
        justify-content: space-between;
        padding: 0.3rem 0;
        font-size: 0.9rem;
    }
    .stat-label { color: #475569; }
    .stat-value { font-weight: 600; color: #1e293b; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Loading Munshi's brain...")
def init_backend():
    embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
    Settings.embed_model = embed_model

    llm = OpenAILike(
        model="qwen2.5-3b-instruct",
        api_base=LLM_BASE_URL,
        api_key="not-needed",
        is_chat_model=True,
        context_window=4096,
        max_tokens=400,
        temperature=0.2,
        timeout=120,
    )
    Settings.llm = llm

    qdrant_client = QdrantClient(host="localhost", port=6333, timeout=60)
    vector_store = QdrantVectorStore(client=qdrant_client, collection_name=COLLECTION_NAME)
    index = VectorStoreIndex.from_vector_store(vector_store=vector_store)

    return index, qdrant_client, embed_model


def get_query_engine(index, top_k=4):
    return index.as_query_engine(
        similarity_top_k=top_k,
        response_mode="compact",
    )


def get_collection_stats(qdrant_client):
    try:
        info = qdrant_client.get_collection(COLLECTION_NAME)
        return info.points_count
    except Exception:
        return 0


def count_documents_on_disk():
    if not DATA_BASE.exists():
        return 0, 0
    clients = sum(1 for d in DATA_BASE.iterdir() if d.is_dir())
    pdfs = sum(1 for _ in DATA_BASE.rglob("*.pdf"))
    return clients, pdfs


def fix_capitalization(name):
    name = name.replace("Techflow", "TechFlow")
    name = name.replace("Llp", "LLP")
    return name


def is_text_pdf(pdf_path):
    try:
        reader = pypdf.PdfReader(str(pdf_path))
        total_text = ""
        for page in reader.pages:
            total_text += page.extract_text() or ""
        return len(total_text.strip()) >= MIN_TEXT_CHARS_FOR_TEXT_PDF
    except Exception:
        return False


def extract_text_pdf(pdf_path):
    reader = pypdf.PdfReader(str(pdf_path))
    pages_text = []
    for page_num, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        pages_text.append((page_num, text))
    return pages_text


def extract_scanned_pdf(pdf_path):
    images = convert_from_path(str(pdf_path), dpi=200, poppler_path=POPPLER_PATH)
    pages_text = []
    for page_num, img in enumerate(images, 1):
        text = pytesseract.image_to_string(img, lang="eng")
        pages_text.append((page_num, text))
    return pages_text


def ingest_single_pdf(pdf_path, client_folder, index):
    """Ingest one PDF into the existing index."""
    is_text = is_text_pdf(pdf_path)
    pdf_type = "text" if is_text else "scanned"

    if is_text:
        pages = extract_text_pdf(pdf_path)
    else:
        pages = extract_scanned_pdf(pdf_path)

    full_text = ""
    for page_num, text in pages:
        full_text += "\n[Page " + str(page_num) + "]\n" + text + "\n"

    doc = Document(
        text=full_text,
        metadata={
            "file_name": Path(pdf_path).name,
            "file_path": str(pdf_path),
            "client": client_folder,
            "pdf_type": pdf_type,
            "num_pages": len(pages),
            "char_count": len(full_text),
        }
    )
    index.insert(doc)
    return pdf_type, len(pages)


st.markdown(f"""
<div class="main-header">
    <h1>📒 Munshi</h1>
    <p>Private AI Assistant for {FIRM_NAME}, Chartered Accountants</p>
</div>
""", unsafe_allow_html=True)

try:
    index, qdrant_client, embed_model = init_backend()
    backend_ready = True
except Exception as e:
    st.error(f"Could not connect to backend: {e}")
    st.info("Make sure (1) the Munshi server is running and (2) Qdrant Docker container is up.")
    backend_ready = False
    st.stop()

with st.sidebar:
    st.markdown("### 📊 Document Index")
    
    n_clients, n_pdfs = count_documents_on_disk()
    n_chunks = get_collection_stats(qdrant_client)
    
    st.markdown(f"""
    <div class="stat-row"><span class="stat-label">Active Clients</span><span class="stat-value">{n_clients}</span></div>
    <div class="stat-row"><span class="stat-label">Documents Indexed</span><span class="stat-value">{n_pdfs}</span></div>
    <div class="stat-row"><span class="stat-label">Searchable Chunks</span><span class="stat-value">{n_chunks}</span></div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("### 📤 Upload Documents")
    
    if DATA_BASE.exists():
        client_folders = sorted([d.name for d in DATA_BASE.iterdir() if d.is_dir()])
        client_options = [fix_capitalization(c.replace("_", " ").title()) for c in client_folders]
        client_map = dict(zip(client_options, client_folders))
        client_options.append("+ New Client")
    else:
        client_options = ["+ New Client"]
        client_map = {}
    
    selected_client_display = st.selectbox(
        "Client",
        options=client_options,
        key="upload_client",
    )
    
    if selected_client_display == "+ New Client":
        new_client_name = st.text_input("New client name", placeholder="e.g. Sharma Industries")
        target_folder = new_client_name.lower().replace(" ", "_") if new_client_name else None
    else:
        target_folder = client_map.get(selected_client_display)
    
    uploaded_files = st.file_uploader(
        "Drop PDFs here",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploader",
    )
    
    if uploaded_files and target_folder and st.button("Ingest Files", use_container_width=True, type="primary"):
        target_dir = DATA_BASE / target_folder
        target_dir.mkdir(parents=True, exist_ok=True)
        
        progress = st.progress(0, text="Starting...")
        success_count = 0
        for i, uploaded_file in enumerate(uploaded_files):
            file_path = target_dir / uploaded_file.name
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            progress.progress((i + 0.5) / len(uploaded_files), text=f"Processing {uploaded_file.name}...")
            try:
                pdf_type, pages = ingest_single_pdf(file_path, target_folder, index)
                progress.progress((i + 1) / len(uploaded_files), text=f"Indexed {uploaded_file.name} ({pdf_type}, {pages}p)")
                success_count += 1
            except Exception as e:
                st.error(f"Failed: {uploaded_file.name} - {e}")
        
        st.success(f"Ingested {success_count}/{len(uploaded_files)} documents into {selected_client_display}")
        st.cache_data.clear()
        time.sleep(1)
        st.rerun()
    
    st.markdown("---")
    
    st.markdown("### 📁 Clients")
    if DATA_BASE.exists():
        for client_dir in sorted(DATA_BASE.iterdir()):
            if client_dir.is_dir():
                pdf_count = len(list(client_dir.glob("*.pdf")))
                client_display = fix_capitalization(client_dir.name.replace("_", " ").title())
                st.markdown(f"**{client_display}**  \n_{pdf_count} documents_")
    
    st.markdown("---")
    
    st.markdown("### 💡 Try Asking")
    examples = [
        "What is Acme Trading's GST demand amount?",
        "How many patients did Dr. Mehta consult in H1?",
        "Show TDS deducted by Patel Textiles in Q2",
        "What is TechFlow's export invoice amount?",
        "Compare turnovers across all clients",
    ]
    for idx, ex in enumerate(examples):
        if st.button(ex, key="example_btn_" + str(idx), use_container_width=True):
            st.session_state.example_question = ex
            st.rerun()
    
    st.markdown("---")
    
    if st.button("🔄 Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.caption("🔒 All data stays on this machine. No internet calls.")
    st.caption("Powered by Qwen 2.5-3B on local CUDA")


if "messages" not in st.session_state:
    st.session_state.messages = []

if "example_question" in st.session_state:
    user_input = st.session_state.example_question
    del st.session_state.example_question
else:
    user_input = None


chat_container = st.container()

with chat_container:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
            if msg["role"] == "assistant" and "sources" in msg:
                with st.expander(f"📄 {len(msg['sources'])} sources"):
                    for i, src in enumerate(msg["sources"], 1):
                        tag_class = "ocr-tag" if src["pdf_type"] == "scanned" else "text-tag"
                        tag_label = "OCR" if src["pdf_type"] == "scanned" else "TEXT"
                        client_display = fix_capitalization(src["client"].replace("_", " ").title())
                        st.markdown(f"""
                        <div class="source-card">
                            <strong>[{i}] {src["file_name"]}</strong>
                            <span class="{tag_class}">{tag_label}</span>
                            <div class="source-meta">
                                Client: {client_display}
                                · Relevance: {src["score"]:.3f}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)


chat_input = st.chat_input("Ask Munshi anything about your client documents...")

prompt = user_input or chat_input

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with chat_container:
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Munshi is reading documents..."):
                start = time.time()
                try:
                    query_engine = get_query_engine(index, top_k=4)
                    response = query_engine.query(prompt)
                    elapsed = time.time() - start
                    
                    answer_text = str(response).strip()
                    
                    sources = []
                    for node in response.source_nodes[:4]:
                        sources.append({
                            "file_name": node.metadata.get("file_name", "unknown"),
                            "client": node.metadata.get("client", "unknown"),
                            "pdf_type": node.metadata.get("pdf_type", "text"),
                            "score": node.score if node.score else 0.0,
                        })
                    
                    st.markdown(answer_text)
                    st.caption(f"⏱️ Answered in {elapsed:.1f}s")
                    
                    with st.expander(f"📄 {len(sources)} sources"):
                        for i, src in enumerate(sources, 1):
                            tag_class = "ocr-tag" if src["pdf_type"] == "scanned" else "text-tag"
                            tag_label = "OCR" if src["pdf_type"] == "scanned" else "TEXT"
                            client_display = fix_capitalization(src["client"].replace("_", " ").title())
                            st.markdown(f"""
                            <div class="source-card">
                                <strong>[{i}] {src["file_name"]}</strong>
                                <span class="{tag_class}">{tag_label}</span>
                                <div class="source-meta">
                                    Client: {client_display}
                                    · Relevance: {src["score"]:.3f}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer_text,
                        "sources": sources,
                    })
                except Exception as e:
                    st.error(f"Error: {e}")
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"Error: {e}",
                    })
    
    st.rerun()