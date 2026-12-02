FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src MIGRATIONS_DIR=/app/migrations
WORKDIR /app
COPY services/platform-api/requirements.lock ./
RUN python -m pip install --no-cache-dir pip==26.3 && python -m pip install --no-cache-dir -r requirements.lock
COPY --chown=65532:65532 services/platform-api/src ./src
COPY --chown=65532:65532 migrations ./migrations
COPY --from=central_catalog --chown=65532:65532 /registry ./agent-catalog/registry
COPY --from=central_catalog --chown=65532:65532 /skills ./agent-catalog/skills
ENV AGENT_CATALOG_DIR=/app/agent-catalog
RUN python -B -c "from aic.transport.http.agent_catalog import roles; roles()"
USER 65532:65532
CMD ["uvicorn", "aic.transport.http.main:app", "--host", "0.0.0.0", "--port", "8000"]
