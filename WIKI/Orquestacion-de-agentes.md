# Orquestación de agentes

El diseño coordina una tarea desde que una persona la registra hasta que dispone de un resultado verificable. Hoy la API registra proyectos, agentes y tareas y escribe eventos de creación en PostgreSQL. El worker arranca como proceso base. El despacho a Temporal, las transiciones y los adaptadores de ejecución requieren implementación. [Integración de servicios](Integracion.md)

## Responsabilidades

| Actor | Responsabilidad |
| --- | --- |
| Persona operadora | Define el objetivo, los criterios de aceptación y el proyecto. Una persona autorizada aprueba gasto, cambios sensibles y merge o release cuando corresponda. |
| Control Tower | Entrada de la fábrica por organización. Permite administrar proyectos, agentes y requisitos mediante Platform API. |
| Agentic SDLC Engine | Define las etapas, entregables y criterios de avance del ciclo de desarrollo. Solicitará a aitomationcore-ai-engine la orquestación de un plan basado en requisitos aprobados. |
| Platform API | Resuelve el tenant, valida permisos, registra el estado de negocio y canaliza las solicitudes de acceso externo mediante adaptadores de FrameworkAgentic. |
| aitomationcore-ai-engine | Orquesta el plan, sus dependencias y asignaciones. Solicita la ejecución de tareas elegibles y consulta sus resultados mediante Platform API. |
| Engine Prompting AI | Motor de prompts que consumirá aitomationcore-ai-engine. Recibirá el contexto autorizado y devolverá el prompt preparado para la tarea. |
| Temporal | Coordina las actividades, las esperas de aprobación, los plazos y la recuperación del workflow. |
| Worker | Carga datos vigentes, aplica reglas de asignación y llama a los adaptadores. |
| Agente asignado | Ejecuta el encargo con las herramientas y el alcance de su configuración. OpenHands se propone para tareas de código. LangGraph puede aportar planificación dentro de una actividad cuando haga falta. |
| Gateway de modelos y CI | El gateway aplica política y presupuesto. CI aporta las evidencias de calidad del cambio. |

El catálogo local define al Agent Orchestrator para la asignación y el despacho y a AI Control Tower para supervisión y escalamiento. El registro de pendientes indica las condiciones para activar estos roles en el runtime. [Pendientes vigentes](../docs/04_decisiones_y_pendientes.md#pendientes-al-30-de-noviembre-de-2026)

## Acceso a servicios externos

Agentic SDLC Engine, aitomationcore-ai-engine y Engine Prompting AI se comunican por red privada. Si un motor requiere acceso a Internet, envía a Platform API la operación solicitada y su contexto de ejecución. FrameworkAgentic verifica el alcance de organización y proyecto, el destino y los permisos vigentes, ejecuta la operación mediante un adaptador autorizado y registra la decisión y la evidencia. El contrato de solicitud y las restricciones de salida quedan pendientes.

## Diseño Temporal en PlantUML

- [Componentes y límites de integración](diagramas/temporal-componentes.puml)
- [Despacho, aprobación y recuperación](diagramas/temporal-secuencia.puml)

Abre la interfaz de PlantUML desplegada en Jetty y pega un archivo .puml por vez para generar PNG o SVG. Con PlantUML CLI puedes generar SVG desde la raíz del repositorio con el comando siguiente. [Servidor PlantUML](https://plantuml.com/server)

~~~powershell
java -jar plantuml.jar -charset UTF-8 -tsvg WIKI/diagramas/temporal-componentes.puml WIKI/diagramas/temporal-secuencia.puml
~~~

La primera prueba local usa una actividad simulada. Comprueba que un despacho duplicado conserva el mismo workflow y que al reiniciar el worker se recupera la ejecución con un solo resultado persistido. MongoDB Atlas se incorpora posteriormente como destino de proyección del outbox.

## Flujo propuesto

~~~mermaid
flowchart TD
    A[Registrar tarea y evento en PostgreSQL] --> B[Motor: resolver dependencias y proponer agente]
    B --> C[Platform API: validar y despachar workflow con ID estable]
    C --> D{¿Ejecución autorizada?}
    D -->|Aprobación pendiente| E[Esperar decisión con plazo]
    E -->|Aprobada| D
    E -->|Rechazada o vencida| F[Registrar bloqueo]
    D -->|Autorizada| G[Ejecutar actividad con límites]
    G --> H[Validar evidencia y registrar resultado]
    H --> I[Revisión humana del PR cuando corresponda]
~~~

1. La API valida el proyecto y registra la tarea y su evento en una transacción. El motor evalúa las dependencias y propone la asignación. Platform API verifica que las dependencias estén satisfechas y que el agente esté autorizado para esa organización. La selección considera estado activo, rol, especialidad, versión de configuración, herramientas permitidas y política de modelo. Si falta un candidato válido, registra el motivo y deja la tarea bloqueada.
2. El despachador inicia el workflow con una clave estable por organización, tarea y ejecución. Si se repite el despacho, reconcilia el workflow existente. El worker conserva la referencia a la versión del agente y revalida permisos vigentes antes de efectos externos.
3. Si hace falta una aprobación, la API registra la decisión y notifica al workflow. Una señal asincrónica puede reanudar la espera. El worker usa la decisión persistida y verifica su vigencia antes de actuar. Toda llamada facturable requiere aprobación humana diaria vigente y reserva atómica previa. [Mensajes de workflow en Temporal](https://docs.temporal.io/encyclopedia/workflow-message-passing)
4. El worker ejecuta el encargo con timeout, herramientas autorizadas e identidad de servicio. Para código, el adaptador entrega referencias a diff, commit y pruebas. El PR conserva esas evidencias para revisión humana. [Diseño de OpenHands](OpenHands.md)

## Estados, recuperación y trazabilidad

La secuencia de negocio propuesta parte de `DRAFT`, pasa por `READY` y `RUNNING`, y puede esperar en `WAITING_APPROVAL` o quedar `BLOCKED`. Los resultados terminales son `SUCCEEDED`, `FAILED` y `CANCELLED`. Una ejecución exitosa con PR indica que la evidencia está lista para revisión. La aprobación del merge se registra por separado.

Una actividad transitoria usa reintentos acotados. Antes de repetir un efecto cuyo resultado sea incierto, revisa su clave idempotente y reconcilia el estado. Un rechazo de permisos o presupuesto exige una nueva decisión válida. La cancelación detiene el trabajo pendiente y pide al adaptador que libere el workspace. El resultado conserva las referencias a efectos ya producidos.

Registra `organization_id`, `project_id`, `work_item_id`, `execution_id` y `correlation_id`, junto con agente, versión, decisión, intento y referencias a evidencias. PostgreSQL debe guardar cada transición y su evento en una transacción. El contrato `WorkItemStatusChanged` ya existe. [Puertos de ejecución](../services/platform-api/src/aic/ports/execution.py) · [Contrato de eventos](SW01-03.md)

## Pruebas de aceptación propuestas

- Una tarea con dependencias pendientes espera. Un agente de otro tenant queda fuera de la asignación.
- Tras reiniciar el worker se recupera el workflow y se conserva un único PR por ejecución.
- Una aprobación vencida bloquea la llamada facturable antes de contactar al proveedor.
- Al cancelar una ejecución de código se libera el workspace y se conservan las evidencias ya producidas.
