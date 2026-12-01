---
name: aitomationcore-ai-engine
description: Planifica y revisa flujos de trabajo de FrameworkAgentic con tareas asignadas por rol, dependencias, estimaciones y evidencias. Usa esta skill para preparar un DAG de trabajo o revisar su avance.
metadata:
  author: AitomationCore
  version: "1.0.0"
  skill-id: AIC-ENGINE-001
---
# AitomationCore AI Engine

1. Identifica la organización, el proyecto, el alcance y los criterios de aceptación. Consulta la [política empresarial](../../policy/enterprise-policy.md) y las decisiones vigentes del proyecto.
2. Arma un DAG con IDs de tarea estables, roles del [registro](../../registry/agents.json), criterios verificables y estimaciones. Usa el [ejemplo de plan](assets/plan.example.json), el [esquema JSON del plan](../../contracts/plan.schema.json) y los [perfiles de capacidad](../../registry/model-profiles.json).
3. Valida el plan desde la raíz del repositorio con el comando siguiente. Usa el archivo real cuando revises un plan de trabajo.

~~~powershell
python -B packages/agent-factory/skills/aitomationcore-ai-engine/scripts/plan_gate.py packages/agent-factory/skills/aitomationcore-ai-engine/assets/plan.example.json
~~~

4. Para una ejecución autorizada, carga el contexto del rol asignado, sus skills pertinentes y el [contrato de tarea](../../contracts/task-envelope.schema.json). La Platform API resuelve identidad, alcance y autorización. La reserva atómica del presupuesto y el despacho corresponden al runtime. El estado candidato READY del validador expresa preparación del plan y su salida siempre deja la autorización de ejecución en falso.
5. Verifica los resultados y su evidencia con el [contrato de resultado](../../contracts/task-result.schema.json) y el [ejemplo](assets/result.example.json). Registra las comprobaciones pendientes como NOT_RUN. La revisión independiente y la certificación siguen la política del catalogo.

Consulta la [integración del catalogo](../../INTEGRACION.md) para el encaje de los workers, Temporal y el gateway.
