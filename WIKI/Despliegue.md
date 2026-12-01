# Diseño de despliegue

## Desarrollo disponible

~~~mermaid
flowchart LR
    B[Navegador] -->|localhost 3000| UI[Control Tower]
    B -->|localhost 8000| API[Platform API]
    UI -->|api:8000| API
    API -->|Modo local| DB[(PostgreSQL en Compose)]
    API -->|Modo Supabase: TLS, Session pooler| S[(PostgreSQL remoto)]
    W[Worker base]
~~~

Compose levanta UI, API y worker. El modo local inicia PostgreSQL con el volumen `postgres_data`. El modo Supabase omite ese contenedor y pasa `SUPABASE_DATABASE_URL` a la API como `DATABASE_URL`. La API usa el esquema `frameworkagentic` en el modo Supabase. Conserva la URI y contraseña en el archivo local ignorado por Git.

~~~sh
docker compose -f infra/local/compose.yaml up -d --build --wait
docker compose --env-file infra/local/.env.supabase -f infra/local/compose.yaml -f infra/local/compose.supabase.yaml up -d --build --wait
~~~

Usa el comando correspondiente al entorno. Verifica UI en el puerto 3000, OpenAPI en `/openapi.json` y base de datos mediante `/health/ready`. `/health/live` comprueba el proceso de la API. Estos checks cubren el arranque del stack actual.

## Integración y piloto propuestos

| Zona | Servicios y acceso |
| --- | --- |
| Entrada HTTPS | Proxy inverso, UI y API. Acceso de personas autenticadas según el entorno. |
| Red privada de aplicación | Motores, Temporal, worker, gateway de modelos y proyector. Identidades por servicio. Los motores solicitan operaciones externas mediante Platform API. |
| Salida a Internet | Adaptadores de FrameworkAgentic con permisos por destino y operación, alcance por organización y proyecto, y registro de auditoría. |
| Red de datos | PostgreSQL y MongoDB con roles separados, TLS y copias de seguridad. |
| Ejecución aislada | Agent Server y workspaces desechables. El worker se conecta por red privada. Las operaciones externas pasan por los adaptadores autorizados de FrameworkAgentic. |
| Código y CI | Gitea y runner de integración separado del runtime de aplicación. PR y revisión humana antes de integrar cambios. |

El despliegue objetivo promueve imágenes identificadas por commit o digest. Ejecuta migraciones mediante un rol dedicado tras verificar respaldo y compatibilidad. Ante un fallo de despliegue, revierte la versión de aplicación compatible con el esquema; los cambios de datos requieren un plan de restauración probado. Mide capacidad del host, latencia del pooler, profundidad del outbox y concurrencia de workspaces antes de habilitar el piloto.

[Compose local](../infra/local/compose.yaml) · [Perfil Supabase](../infra/local/compose.supabase.yaml) · [CI y seguridad](SW01-05.md)
