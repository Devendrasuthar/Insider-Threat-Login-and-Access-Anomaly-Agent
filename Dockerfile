# Group 8B dashboard. Ollama runs on the host; the container reaches it via host.docker.internal.
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV APP_HOST=0.0.0.0 \
    OLLAMA_URL=http://host.docker.internal:11434 \
    PYTHONUNBUFFERED=1
EXPOSE 7860
CMD ["python", "app.py"]
