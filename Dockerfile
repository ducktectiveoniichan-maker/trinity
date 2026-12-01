# Any container host (Fly, Railway, Cloud Run, Hugging Face Spaces). Endpoint: https://<host>/mcp
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install . && useradd -m trinity
USER trinity
# Hugging Face Spaces expects 7860; other hosts override $PORT.
ENV PORT=7860
EXPOSE 7860
CMD ["trinity"]
