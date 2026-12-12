FROM python:3.12-slim
WORKDIR /app

# Install dependencies first so Docker caches this layer between code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY Binomial_tree.py .

# Render (and similar hosts) set $PORT; default to 8000 locally
ENV PORT=8000
EXPOSE 8000
CMD uvicorn Binomial_tree:app --host 0.0.0.0 --port $PORT
