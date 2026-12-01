# Diseño de integración

## Flujo objetivo de una tarea

~~~mermaid
sequenceDiagram
    actor O as Operador
    participant A as Platform API
    participant P as PostgreSQL
    participant D as Despachador
    participant T as Temporal
    participant W as Worker
    participant H as OpenHands
    participant G as Gitea y CI
    participant M as Proyector y MongoDB
    O->>A: Crear tarea
    A->>P: Guardar tarea y evento en una transacción
    A-->>O: Recurso y X-Trace-Id
    D->>P: Leer evento de tarea pendiente
    D->>T: Iniciar workflow con ID estable
    T->>W: Ejecutar actividades
    W->>A: Validar permisos, política de modelo y gasto
    W->>H: Ejecutar tarea en workspace aprobado
    H-->>W: Diff y evidencia
    W->>G: Publicar rama y PR tras validar el diff
    W->>A: Registrar resultado
    A->>P: Guardar cambio y evento
    M->>P: Consumir eventos confirmados
    O->>G: Revisar el PR
~~~

La API y el outbox de creación están implementados. El despacho, las actividades, el registro de transiciones y la proyección son el flujo objetivo. Los contratos de eventos ya incluyen `WorkItemStatusChanged` para la futura emisión.

| Enlace | Contrato y control |
| --- | --- |
| Control Tower → API | OpenAPI sobre HTTPS en el piloto. La identidad determina el tenant y la API limita consultas y acciones. |
| API → PostgreSQL | Transacción de recurso y outbox. El evento transporta ID, tipo, versión, ámbito y correlación. |
| Despachador → Temporal | ID estable por organización, tarea y ejecución. Una respuesta de workflow ya iniciado se reconcilia con el estado existente. |
| Worker → adaptadores | Timeout, cancelación y claves idempotentes para operaciones externas. El worker solicita autorización antes de consumo facturable. |
| Worker → Gitea/CI | Reutiliza rama y PR si ya existen tras un reintento. Guarda referencias a diff, commit, PR y pruebas. |
| Proyector → MongoDB | Entrega al menos una vez. Aplica upsert y registra avance durable por consumidor. |

Despacho y proyección requieren confirmaciones independientes. Antes de activar ambos consumidores, definir un registro durable de entregas por `event_id + consumidor` o un cursor que preserve la recuperación ante fallos. El campo actual `published_at` por sí solo representa un único avance y no expresa ambas confirmaciones. [Outbox y esquema SQL](Base-de-datos-SQL.md)

Los errores transitorios se reintentan con un límite y una espera creciente. Un rechazo de permiso, presupuesto o contrato detiene la actividad hasta que se corrija la causa. Si hay incertidumbre después de una operación externa, consulta el estado por su clave antes de repetirla. [Actividades de Temporal](https://docs.temporal.io/activities)

Usa `X-Trace-Id` y `correlation_id` para enlazar API y eventos. Propaga `organization_id`, `project_id`, `work_item_id` y `execution_id` donde correspondan. Las pruebas de integración deben simular un reintento después de publicar un PR y otro después de proyectar un evento, para verificar que se conserva un único efecto.

[OpenAPI y eventos](SW01-03.md) · [Despliegue](Despliegue.md) · [OpenHands](OpenHands.md)
