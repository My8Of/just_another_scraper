FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml .
COPY README.md .
COPY app/ ./app/

# Install uv if user uses it, or pip
RUN pip install --no-cache-dir httpx beautifulsoup4 pydantic

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "app.main"]
