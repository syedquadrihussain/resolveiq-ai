FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
COPY requirements.txt .
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu && grep -v -i -E "^(pywin32|colorama|torch)==" requirements.txt > /tmp/requirements.txt && pip install -r /tmp/requirements.txt
COPY app ./app
COPY docs ./docs
EXPOSE 8000
CMD ["sh", "-c", "python -m app.init_db && python -m app.ingest && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
