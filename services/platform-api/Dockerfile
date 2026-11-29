FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src
WORKDIR /app
COPY requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock
COPY --chown=65532:65532 src ./src
USER 65532:65532
CMD ["uvicorn", "aic.transport.http.main:app", "--host", "0.0.0.0", "--port", "8000"]
