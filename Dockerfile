# The demo server, for any container host: Hugging Face Spaces (Docker SDK,
# port 7860) or Google Cloud Run (sets $PORT). Built and run the same way on
# both; only where the secret is entered differs. See docs/DEPLOY.md.
#
# The Groq key is NOT in this image. It is read from the environment at run
# time, where the host's secret store puts it. .dockerignore keeps .env out
# of the build context, so it cannot be copied in by accident either.

FROM python:3.12-slim

# Hugging Face runs Docker Spaces as uid 1000; Cloud Run does not mind.
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    HF_HOME=/home/user/.cache/huggingface \
    PYTHONUNBUFFERED=1 \
    TOKENIZERS_PARALLELISM=false
WORKDIR /home/user/app

COPY --chown=user requirements.txt requirements-deploy.txt ./
RUN pip install --no-cache-dir --user torch==2.15.0 \
        --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir --user -r requirements-deploy.txt -c requirements.txt

# Both models are downloaded at build time, so a cold start loads them from
# disk instead of fetching them from the Hub while a visitor waits.
RUN python -c "from sentence_transformers import SentenceTransformer, CrossEncoder; \
SentenceTransformer('all-MiniLM-L6-v2', device='cpu'); \
CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2', device='cpu')"

# The code, and the two index files the server reads. The index holds chunk
# text from nabilbank.com; it is gitignored in the public repository, so it
# arrives in the build context from your machine (see docs/DEPLOY.md).
COPY --chown=user answer.py app.py display.py embed.py limits.py search.py ./
COPY --chown=user static ./static
COPY --chown=user data/embeddings.npy data/chunk_meta.jsonl ./data/

# Limits on, one proxy in front (the host's), no access log: uvicorn's access
# log is the one place an IP address would otherwise be written.
ENV RATE_LIMITS=on \
    TRUSTED_PROXY_HOPS=1 \
    EMBED_DEVICE=cpu
EXPOSE 7860
CMD ["sh", "-c", "exec uvicorn app:app --host 0.0.0.0 --port ${PORT:-7860} --no-access-log"]
