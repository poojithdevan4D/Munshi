from openai import OpenAI
import time

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="not-needed"
)

print("=== Munshi Chat Test ===\n")

questions = [
    "What is GST?",
    "What's the difference between CGST and SGST?",
    "List 3 common reasons a CA firm might receive a GST notice."
]

for q in questions:
    print(f"Q: {q}")
    start = time.time()
    
    response = client.chat.completions.create(
        model="qwen2.5-3b-instruct",
        messages=[
            {"role": "system", "content": "You are Munshi, an AI assistant for Indian chartered accountants. Be precise and concise."},
            {"role": "user", "content": q}
        ],
        max_tokens=250,
        temperature=0.3
    )
    
    elapsed = time.time() - start
    answer = response.choices[0].message.content
    tokens = response.usage.completion_tokens
    
    print(f"A: {answer}")
    print(f"   [{tokens} tokens in {elapsed:.1f}s -- {tokens/elapsed:.1f} tok/s]\n")

print("=== Done ===")