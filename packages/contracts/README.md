# Contratos SW01-03

[OpenAPI](openapi.json) describe la API de Projects, Agents y WorkItems. FastAPI publica el mismo documento en `/openapi.json`. El token local establece el tenant. `X-Trace-Id` correlaciona la respuesta HTTP con el evento del outbox.

Los [esquemas de eventos](events/) describen la versión 1 de los mensajes de dominio. `published_at` y `attempts` son campos internos del outbox. `WorkItemStatusChanged` está definido para la futura transición de estado, que aún no se implementa en la API.

Desde la raíz del repositorio, con Python 3.12, instala las dependencias y ejecuta la validación que usa CI.

```powershell
python -m pip install -r services/platform-api/requirements.lock -r packages/contracts/requirements.txt
$env:PYTHONPATH = "services/platform-api/src"
python scripts/contracts.py --check
```

Cuando cambien las rutas, los modelos o el contrato de eventos, ejecuta `python scripts/contracts.py` con el mismo `PYTHONPATH` para regenerar los archivos.
