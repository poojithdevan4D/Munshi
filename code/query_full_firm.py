"""
Munshi - Query Full CA Firm Dataset
Asks questions that span multiple clients and document types.
Tests both text PDF and scanned PDF retrieval.
"""

from llama_index.core import VectorStoreIndex, Settings, StorageContext
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.openai_like import OpenAILike
from qdrant_client import QdrantClient

COLLECTION_NAME = "munshi_sharma_associates"
LLM_BASE_URL = "http://localhost:8000/v1"

print("="*70)
print("MUNSHI - FULL FIRM Q&A DEMO")
print("="*70)

print("\n[1/3] Loading models...")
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

print("\n[2/3] Connecting to Qdrant collection: " + COLLECTION_NAME)
qdrant_client = QdrantClient(host="localhost", port=6333, timeout=60)
vector_store = QdrantVectorStore(client=qdrant_client, collection_name=COLLECTION_NAME)
storage_context = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex.from_vector_store(vector_store=vector_store)

query_engine = index.as_query_engine(
    similarity_top_k=4,
    response_mode="compact",
)

print("\n[3/3] Running queries...\n")

questions = [
    # Typed PDF, single client
    "What was the total demand amount in the GST notice received by Acme Trading?",
    
    # Cross-client comparison
    "Which clients of Sharma & Associates are registered for GST? List them with their GSTINs.",
    
    # Specific client, specific document
    "What was the total TDS deducted by Patel Textiles in Q2 FY 2024-25?",
    
    # SCANNED PDF query - tests OCR
    "What discrepancy did Patel Textiles get a pre-show cause notice about, and for what amount?",
    
    # SCANNED PDF query - tests OCR  
    "How many patients did Dr. Mehta consult in the first half of FY 2024-25, and what were the total fees?",
    
    # Cross-document reasoning
    "Which client has the highest annual turnover among Sharma's clients, and what is it?",
]

for i, q in enumerate(questions, 1):
    print("=" * 70)
    print("Q" + str(i) + ": " + q + "\n")
    
    try:
        response = query_engine.query(q)
        print("A: " + str(response).strip() + "\n")
        
        print("Sources:")
        for j, node in enumerate(response.source_nodes[:3], 1):
            file_name = node.metadata.get("file_name", "unknown")
            client = node.metadata.get("client", "unknown")
            pdf_type = node.metadata.get("pdf_type", "unknown")
            score = node.score if node.score else 0.0
            tag = "[OCR]" if pdf_type == "scanned" else "[TXT]"
            print("  [" + str(j) + "] " + tag + " " + client + "/" + file_name + "  (score: " + "{:.3f}".format(score) + ")")
    except Exception as e:
        print("ERROR: " + str(e))
    
    print()

print("=" * 70)
print("Done.")