print("=== Munshi RAG Setup Smoke Test ===\n")

# Test 1: Qdrant connection
print("[1/4] Testing Qdrant connection...")
from qdrant_client import QdrantClient
client = QdrantClient(host="localhost", port=6333)
collections = client.get_collections()
print(f"      Connected. Existing collections: {collections}\n")

# Test 2: Embedding model (downloads ~130 MB on first run)
print("[2/4] Loading local embedding model (first run downloads ~130 MB)...")
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

text1 = "What is GST?"
text2 = "Tell me about Goods and Services Tax"
text3 = "How do I bake a cake?"

emb1 = embed_model.get_text_embedding(text1)
emb2 = embed_model.get_text_embedding(text2)
emb3 = embed_model.get_text_embedding(text3)
print(f"      Each embedding is a list of {len(emb1)} numbers")

import numpy as np
def cosine(a, b):
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

sim_12 = cosine(emb1, emb2)
sim_13 = cosine(emb1, emb3)
print(f"      Similarity('What is GST?' vs 'Tell me about Goods and Services Tax'): {sim_12:.3f}  (HIGH expected)")
print(f"      Similarity('What is GST?' vs 'How do I bake a cake?'): {sim_13:.3f}  (LOW expected)\n")

# Test 3: OCR
print("[3/4] Testing Tesseract OCR...")
import pytesseract
from PIL import Image, ImageDraw

img = Image.new("RGB", (400, 80), color="white")
d = ImageDraw.Draw(img)
d.text((10, 25), "Hello Munshi! Test OCR 123.", fill="black")

text = pytesseract.image_to_string(img).strip()
print(f"      OCR extracted: '{text}'\n")

# Test 4: Poppler (PDF -> Image conversion path)
print("[4/4] Testing Poppler PDF->Image conversion...")
from pdf2image import pdfinfo_from_path
import os

POPPLER_PATH = r"C:\Munshi\poppler\poppler-25.12.0\Library\bin"

if not os.path.exists(POPPLER_PATH):
    print(f"      ERROR: Poppler path not found: {POPPLER_PATH}")
else:
    print(f"      Poppler binaries found at: {POPPLER_PATH}")
    print(f"      pdftoppm.exe exists: {os.path.exists(os.path.join(POPPLER_PATH, 'pdftoppm.exe'))}")
    print(f"      (We'll test with real PDF in next step)\n")

print("=== All smoke tests passed if you got here without errors ===")