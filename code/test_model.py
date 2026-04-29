from llama_cpp import Llama
import time

# Try maximum offload first - if it crashes, we step down
GPU_LAYERS = 99  # 99 = "all layers", llama.cpp will offload everything possible

print(f"Loading model with n_gpu_layers={GPU_LAYERS}...")
start = time.time()

llm = Llama(
    model_path=r"C:\Munshi\models\qwen2.5-3b-instruct-q4_k_m.gguf",
    n_ctx=4096,
    n_gpu_layers=GPU_LAYERS,
    n_batch=512,           # Larger batch = faster prompt processing
    n_threads=8,           # Use 8 CPU threads (your i5-12500H has 16 logical cores)
    flash_attn=True,       # Faster attention computation
    verbose=True           # SHOW US what's happening with VRAM
)

print(f"\nLoaded in {time.time() - start:.1f}s\n")

question = "What is GST in India? Answer in 2 sentences."
print(f"Q: {question}\n")

start = time.time()
response = llm(
    f"<|im_start|>user\n{question}<|im_end|>\n<|im_start|>assistant\n",
    max_tokens=200,
    stop=["<|im_end|>"],
    echo=False
)
elapsed = time.time() - start

answer = response['choices'][0]['text'].strip()
tokens = response['usage']['completion_tokens']

print(f"A: {answer}\n")
print(f"Generated {tokens} tokens in {elapsed:.1f}s ({tokens/elapsed:.1f} tok/s)")