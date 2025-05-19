#!/bin/bash
python3 -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen2.5-1.5B-Instruct \
  --port 8000 \
  --tensor-parallel-size 1 \
  --dtype float16
