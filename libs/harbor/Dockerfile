FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir --upgrade pip

COPY pyproject.toml uv.lock README.md /app/
COPY deepagents_harbor /app/deepagents_harbor

RUN pip install --no-cache-dir .

EXPOSE 8000

CMD ["uvicorn", "deepagents_harbor.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
