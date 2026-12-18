FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY proteintracker/ ./proteintracker/
COPY config.py .
COPY migrations/ ./migrations/
COPY wsgi.py .


CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-8000} wsgi:app"]




