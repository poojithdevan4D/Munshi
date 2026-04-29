# Munshi Server Launcher (Native llama.cpp binary)
# Runs the OpenAI-compatible server with optimized settings for RTX 3050 (4GB VRAM)

Write-Host "`n=== Starting Munshi Server ===" -ForegroundColor Cyan
Write-Host "Engine: llama.cpp native (CUDA 12.4)" -ForegroundColor Gray
Write-Host "Model: Qwen2.5-3B-Instruct Q4_K_M" -ForegroundColor Gray
Write-Host "URL: http://localhost:8000" -ForegroundColor Yellow
Write-Host "Web UI: http://localhost:8000" -ForegroundColor Yellow
Write-Host "API Docs: http://localhost:8000/docs (if available)" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop`n" -ForegroundColor Gray

cd C:\Munshi\llama-server

.\llama-server.exe `
    --model C:\Munshi\models\qwen2.5-3b-instruct-q4_k_m.gguf `
    --ctx-size 4096 `
    --n-gpu-layers 99 `
    --batch-size 512 `
    --threads 8 `
    --flash-attn on `
    --host 0.0.0.0 `
    --port 8000 `
    --alias qwen2.5-3b-instruct