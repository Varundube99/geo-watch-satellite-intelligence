FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 libgl1 \
    && rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch (~180 MB instead of ~2.5 GB CUDA wheels)
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api_server.py track_identifier.py llm_decision_engine.py ./
COPY module1/urban_development ./module1/urban_development
COPY module1/model/hr_semicd_net.py ./module1/model/hr_semicd_net.py
COPY module2/unified_disaster_engine.py ./module2/unified_disaster_engine.py
COPY module2/cyclone/cyclone_assessment_engine.py ./module2/cyclone/cyclone_assessment_engine.py
COPY module3/agriculture/agriculture_assessment_engine.py ./module3/agriculture/agriculture_assessment_engine.py
COPY web ./web

# Fetch UI sample imagery cleanly from Hugging Face Hub during Docker build
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('dubevarun/hr-semicdnet-weights', allow_patterns=['samples/*.png'], local_dir='.')"

ENV RENDER=true
ENV MAX_CACHED_MODELS=1
ENV MALLOC_ARENA_MAX=2
ENV OMP_NUM_THREADS=1
ENV HF_MODEL_REPO=dubevarun/hr-semicdnet-weights

EXPOSE 8000

CMD ["sh", "-c", "uvicorn api_server:app --host 0.0.0.0 --port ${PORT:-8000}"]
