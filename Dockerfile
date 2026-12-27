FROM python:3.13-slim

WORKDIR /app
ENV PYTHONPATH=/app/src
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir ".[api,simulator]"
COPY api ./api
COPY configs ./configs
COPY artifacts ./artifacts
COPY simulator ./simulator
COPY run_api.py ./

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
