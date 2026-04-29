"""
Munshi - Full Client Ingestion Pipeline
- Walks through all 5 client folders
- Auto-detects text PDFs vs scanned PDFs
- Text PDFs: extracts via pypdf (fast)
- Scanned PDFs: runs OCR via Tesseract (slower)
- Tags each chunk with metadata
- Stores all in Qdrant collection 'munshi_sharma_associates'
"""

import os
from pathlib import Path
import pypdf
from pdf2image import convert_from_path
import pytesseract
from PIL import Image

from llama_index.core import VectorStoreIndex, Document, Settings, StorageContext
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from qdrant_client import QdrantClient

BASE_DIR = r"C:\Munshi\data\sharma_associates"
COLLECTION_NAME = "munshi_sharma_associates"
POPPLER_PATH = r"C:\Munshi\poppler\poppler-25.12.0\Library\bin"
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

MIN_TEXT_CHARS_FOR_TEXT_PDF = 100


def is_text_pdf(pdf_path):
    """Quick check: does pypdf extract reasonable text? If not, it's a scanned PDF."""
    try:
        reader = pypdf.PdfReader(pdf_path)
        total_text = ""
        for page in reader.pages:
            total_text += page.extract_text() or ""
        return len(total_text.strip()) >= MIN_TEXT_CHARS_FOR_TEXT_PDF
    except Exception as e:
        print("      WARNING: pypdf failed: " + str(e))
        return False


def extract_text_pdf(pdf_path):
    """Extract text from a typed PDF."""
    reader = pypdf.PdfReader(pdf_path)
    pages_text = []
    for page_num, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        pages_text.append((page_num, text))
    return pages_text


def extract_scanned_pdf(pdf_path):
    """OCR a scanned PDF using Tesseract."""
    images = convert_from_path(pdf_path, dpi=200, poppler_path=POPPLER_PATH)
    pages_text = []
    for page_num, img in enumerate(images, 1):
        text = pytesseract.image_to_string(img, lang="eng")
        pages_text.append((page_num, text))
    return pages_text


def load_pdf_as_document(pdf_path, client_folder):
    """Load a single PDF as a LlamaIndex Document, with metadata."""
    pdf_path_str = str(pdf_path)
    is_text = is_text_pdf(pdf_path_str)
    pdf_type = "text" if is_text else "scanned"

    print("   [" + pdf_type.upper() + "] " + pdf_path.name)

    if is_text:
        pages = extract_text_pdf(pdf_path_str)
    else:
        pages = extract_scanned_pdf(pdf_path_str)

    full_text = ""
    for page_num, text in pages:
        full_text += "\n[Page " + str(page_num) + "]\n" + text + "\n"

    char_count = len(full_text)
    if char_count < 50:
        print("      WARNING: extracted only " + str(char_count) + " chars (likely poor OCR or empty PDF)")

    return Document(
        text=full_text,
        metadata={
            "file_name": pdf_path.name,
            "file_path": pdf_path_str,
            "client": client_folder,
            "pdf_type": pdf_type,
            "num_pages": len(pages),
            "char_count": char_count,
        }
    )


def main():
    print("="*70)
    print("MUNSHI - INGESTING ALL CLIENT DOCUMENTS")
    print("="*70)

    # --- Setup embedding model ---
    print("\n[1/4] Loading embedding model...")
    embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
    Settings.embed_model = embed_model
    print("      Done.")

    # --- Walk all clients & PDFs ---
    print("\n[2/4] Walking client folders & extracting text...")
    documents = []
    base = Path(BASE_DIR)

    for client_folder in sorted(os.listdir(base)):
        client_dir = base / client_folder
        if not client_dir.is_dir():
            continue
        print("\n   Client: " + client_folder)
        for pdf_file in sorted(client_dir.glob("*.pdf")):
            doc = load_pdf_as_document(pdf_file, client_folder)
            documents.append(doc)

    print("\n      Total documents loaded: " + str(len(documents)))
    print("      Text PDFs:    " + str(sum(1 for d in documents if d.metadata['pdf_type'] == 'text')))
    print("      Scanned PDFs: " + str(sum(1 for d in documents if d.metadata['pdf_type'] == 'scanned')))

    # --- Connect to Qdrant ---
    print("\n[3/4] Connecting to Qdrant (with extended timeout for indexing)...")
    qdrant_client = QdrantClient(host="localhost", port=6333, timeout=120)

    existing = [c.name for c in qdrant_client.get_collections().collections]
    if COLLECTION_NAME in existing:
        print("      Deleting existing collection '" + COLLECTION_NAME + "' for clean re-index...")
        qdrant_client.delete_collection(COLLECTION_NAME)

    vector_store = QdrantVectorStore(client=qdrant_client, collection_name=COLLECTION_NAME)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # --- Build the index ---
    print("\n[4/4] Building vector index (chunking + embedding + storing)...")
    index = VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context,
        show_progress=True,
    )

    print("\n" + "="*70)
    print("INGESTION COMPLETE")
    print("="*70)
    print("Collection name: " + COLLECTION_NAME)
    print("Total source documents: " + str(len(documents)))
    print("View in Qdrant dashboard: http://localhost:6333/dashboard")


if __name__ == "__main__":
    main()