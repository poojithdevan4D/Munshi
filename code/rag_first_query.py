"""
Munshi RAG - First End-to-End Query
- Reads PDFs from acme_trading folder
- Chunks them, embeds them, stores in Qdrant
- Asks Munshi a question, retrieves relevant chunks, generates answer with citations
"""

import os
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings, StorageContext
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.openai_like import OpenAILike
from qdrant_client import QdrantClient

# ------- CONFIG -------
DATA_DIR = r"C:\Munshi\data\sharma_associates\acme_trading"
COLLECTION_NAME = "munshi_acme_trading"
LLM_BASE_URL = "http://localhost:8000/v1"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# ------- SETUP MODELS -------
print("[1/5] Loading embedding model...")
embed_model = HuggingFaceEmbedding(model_name=EMBEDDING_MODEL)
Settings.embed_model = embed_model

print("[2/5] Connecting to Munshi LLM server...")
llm = OpenAILike(
    model="qwen2.5-3b-instruct",
    api_base=LLM_BASE_URL,
    api_key="not-needed",
    is_chat_model=True,
    context_window=4096,
    max_tokens=512,
    temperature=0.2,
)
Settings.llm = llm

# Test LLM is reachable
test_response = llm.complete("Say 'OK' if you can hear me.")
print(f"      LLM response test: {test_response.text.strip()[:50]}")

# ------- SETUP QDRANT -------
print("[3/5] Connecting to Qdrant...")
qdrant_client = QdrantClient(host="localhost", port=6333, timeout=60)

# Delete collection if it exists (so we start fresh each run during testing)
existing_collections = [c.name for c in qdrant_client.get_collections().collections]
if COLLECTION_NAME in existing_collections:
    print(f"      Deleting existing collection '{COLLECTION_NAME}' for clean re-index...")
    qdrant_client.delete_collection(COLLECTION_NAME)

vector_store = QdrantVectorStore(
    client=qdrant_client,
    collection_name=COLLECTION_NAME,
)
storage_context = StorageContext.from_defaults(vector_store=vector_store)

# ------- INGEST DOCUMENTS -------
print("[4/5] Reading and indexing documents from:")
print(f"      {DATA_DIR}")

# Use pypdf directly for reliable text extraction
from llama_index.core import Document
import pypdf
from pathlib import Path

documents = []
for pdf_file in Path(DATA_DIR).glob("*.pdf"):
    reader = pypdf.PdfReader(str(pdf_file))
    full_text = ""
    for page_num, page in enumerate(reader.pages, 1):
        page_text = page.extract_text()
        full_text += f"\n[Page {page_num}]\n{page_text}\n"
    
    doc = Document(
        text=full_text,
        metadata={
            "file_name": pdf_file.name,
            "file_path": str(pdf_file),
            "num_pages": len(reader.pages),
        }
    )
    documents.append(doc)
    print(f"      Loaded: {pdf_file.name} ({len(reader.pages)} pages, {len(full_text)} chars)")
print(f"      Loaded {len(documents)} document chunks (LlamaIndex auto-chunked the PDFs)")

print("      Building index (chunking + embedding + storing in Qdrant)...")
index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context,
    show_progress=True,
)
print(f"      Index built. Stored in Qdrant collection: '{COLLECTION_NAME}'")

# ------- QUERY -------
print("\n[5/5] Asking Munshi a question with RAG context...\n")

query_engine = index.as_query_engine(
    similarity_top_k=4,
    response_mode="compact",
)

questions = [
    "What is the total demand amount in the GST show cause notice received by Acme Trading?",
    "What was Acme Trading's total taxable value of outward supplies in April 2024?",
    "How many sales transactions did Acme Trading have in Q1 FY 2024-25, and what was the total amount?",
]

for q in questions:
    print(f"=" * 70)
    print(f"Q: {q}\n")
    response = query_engine.query(q)
    print(f"A: {response}\n")
    
    print("Sources (chunks the model used to answer):")
    for i, node in enumerate(response.source_nodes, 1):
        source_file = node.metadata.get("file_name", "unknown")
        score = node.score if node.score else 0.0
        snippet = node.text[:150].replace("\n", " ")
        print(f"  [{i}] {source_file}  (relevance: {score:.3f})")
        print(f"      \"{snippet}...\"")
    print()

print("=" * 70)
print("Done. Munshi just answered questions using your real CA documents!")