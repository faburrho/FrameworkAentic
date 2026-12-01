# Backlog de implementación SW01-06
FrameworkAgentic · AitomationCore AI Software Factory · MVP

Las cuatro decisiones de arquitectura están aceptadas. Todas las tareas siguientes están pendientes. Los identificadores .01 a .08 son subtareas de SW01-06. Los responsables son roles para asignación.

## Política de ejecución del agente

La primera actividad es producir el plan. El agente puede inspeccionar el repositorio con herramientas gratuitas y consumir tokens dentro de su asignación para elaborarlo. El presupuesto de planificación forma parte del total. Si desconoce la asignación disponible, debe obtenerla antes de iniciar trabajo que consuma tokens. La cuota general es de 300.000 tokens por día para la fábrica. Cada tarea usa como máximo el menor valor entre su saldo asignado y el saldo diario disponible.

El plan debe identificar alcance, dependencias, pasos, archivos previstos, pruebas, recuperación, herramientas y costo estimado, y distribuir los tokens entre planificación, implementación y validación. Registrar tokens ya consumidos, saldo y estimación restante. La estimación debe incluir entrada y salida. Al terminar el plan, el agente puede iniciar el trabajo cubierto por su asignación y autorizaciones vigentes.

Antes de cada llamada, comprobar y reservar capacidad para la entrada y el máximo de salida. Si la siguiente operación puede superar el saldo, pausar antes de ejecutarla. Si el proveedor reporta un exceso ya ocurrido, registrar el consumo real y detener las llamadas siguientes. Una herramienta gratuita o de bajo costo con política vigente y validación satisfactoria se ejecuta automáticamente. Tratar costo desconocido o fallback sin cobertura como pendiente de aprobación. Aplicar estas reglas también a reintentos, herramientas delegadas y procesos automáticos.

Al pausar, guardar tarea, paso completado, trabajo restante, consumo y reserva, herramienta, motivo, tokens adicionales o costo máximo solicitado con moneda, y alternativa gratuita o de menor alcance. El director puede aprobar, rechazar o solicitar replanificación. Registrar decisión, identidad, alcance, límites y vigencia. Reanudar desde el punto guardado solo cuando se resuelvan todos los bloqueos. Una ampliación por tarea debe caber en el saldo diario. Al agotarse la cuota diaria, replanificar para la siguiente ventana. Un presupuesto monetario vigente y una ampliación de tokens son autorizaciones distintas. Una política aprobada puede cubrir el primer uso y los usos posteriores de una herramienta. Para gasto medido, la aprobación diaria puede cubrir varias llamadas dentro del monto autorizado.

## Dependencia de SW01-07

El detalle del catálogo, políticas por operación, autorización antes del despacho y rutas alternativas se implementa en la historia hermana **SW01-07**, documentada en **Backlog_SW01-07.md**. SW01-06.03 proporciona el ledger y las reservas atómicas. SW01-06.07 valida la integración de ambos componentes.

## Selección del LLM por paso

El planificador elige el perfil mínimo que pueda cumplir el criterio de aceptación y explica qué error tendría consecuencias para el proyecto. Reutilizar primero scripts o soluciones verificadas si el paso es determinista. Para clasificación, extracción y resúmenes, priorizar Qwen local vía Ollama cuando el modelo instalado tenga capacidad y contexto suficientes. Si hace falta un servicio externo, aplicar las reglas de aprobación antes de invocarlo.

Instant, Medium, High y Extra High son los perfiles de razonamiento preferidos de la familia GPT-6 en este proyecto. El agente debe resolver cada perfil contra el catálogo disponible del AI Router y registrar el proveedor, el identificador real, la versión o etiqueta y el nivel de razonamiento admitido. La tabla orienta la selección inicial. La disponibilidad, la tarifa y la capacidad del modelo local se comprueban al elaborar el plan.

| Tarea | Perfil recomendado por paso | Motivo y criterio para ajustar |
|---|---|---|
| .01 Plan de implementación | Qwen local para inventario y clasificación. High para elaborar el plan transversal. | Hay que ordenar dependencias de identidad, persistencia, ejecución y presupuesto. Si el cambio posterior solo actualiza una estimación con alcance conocido, basta Medium. |
| .02 ADR | Qwen local o Instant para trasladar decisiones ya aprobadas. High para resolver contradicciones entre ADR. | La transcripción se comprueba contra la decisión original. Un conflicto que afecte permisos o consistencia exige revisión arquitectónica. |
| .03 Presupuesto | High para diseñar reservas y conciliación. Medium para implementar reglas ya especificadas. | Un error concurrente puede duplicar gasto. Usar Extra High solo si queda sin resolver cómo recuperar el saldo tras fallos parciales entre proveedor y base de datos. |
| .04 Outbox | Medium para implementar el patrón aprobado. High para revisar idempotencia, orden y recuperación. | La prueba decisiva reproduce una caída después de proyectar el evento y antes de confirmarlo. |
| .05 Identidad | Medium para configurar el mapeo documentado. High para revisar revocación y permisos entre organizaciones. | Un mapeo incorrecto puede conceder acceso a datos de otro proyecto. La activación depende de evidencia de login, baja y aislamiento. |
| .06 OpenHands | High para diseñar y revisar el aislamiento de la VM. Medium para aplicar la configuración revisada. | La separación de credenciales, red y almacenamiento afecta al host. Considerar Extra High si una restricción del T420 obliga a rediseñar varias fronteras de confianza. |
| .07 QA integral | High para diseñar escenarios de fallo entre servicios. Medium para implementar las pruebas. Ejecutarlas con el runner. | Cubrir rechazo, vencimiento, concurrencia y reanudación. El resultado lo determina la evidencia de ejecución. |
| .08 Cierre | Qwen local o Instant para compilar evidencias. High solo para analizar una discrepancia técnica pendiente. | Cada conclusión debe enlazar con una prueba. El director conserva la decisión de cierre. |

### Registro obligatorio en el plan de implementación

Por cada paso que use un LLM, registrar la tarea, entregable, complejidad, motivo, perfil recomendado, modelo real disponible, contexto requerido, tokens previstos de entrada y salida, reserva máxima, costo máximo con moneda y aprobación aplicable. Para un paso determinista, registrar el comando o script previsto y cero tokens de inferencia.

**Ejemplo para .04:** implementar el worker con Medium y reservar High para la revisión del caso de caída. Registrar ambas llamadas por separado. Si la implementación ya existe en el catálogo y pasa los criterios del outbox, reutilizarla y presupuestar solo la revisión necesaria.

Si el modelo elegido no está disponible, no admite el contexto necesario o su salida incumple el criterio de aceptación, documentar qué falló y reevaluar el perfil. Antes de cambiar de modelo, recalcular la reserva y el costo del trabajo restante. Si supera la asignación o introduce un proveedor, modelo o herramienta facturable fuera de la autorización vigente, guardar el avance y solicitar aprobación humana. Registrar al finalizar el modelo utilizado, tokens reales, costo y resultado para afinar futuras selecciones.

## Tareas en orden de ejecución

| ID | Responsable | Trabajo y entrega | Dependencia | Criterio de aceptación |
|---|---|---|---|---|
| .01 | Agente planificador | Inspeccionar el estado actual y registrar el plan versionado en el backlog interno por proyecto, con pasos, agentes, dependencias, estimaciones y puntos de reanudación. | Asignación inicial conocida | Antes de modificar código, instalar herramientas o desplegar, existe un plan versionado que compara complejidad, modelo elegido y justificación por paso, tokens, costo y herramientas contra las autorizaciones disponibles. |
| .02 | Agente de arquitectura | Registrar cuatro ADR independientes. Vincular cada uno con su implementación y sus pruebas. | .01 | Los ADR identifican Keycloak + LLDAP, outbox PostgreSQL, reservas PostgreSQL + LiteLLM y VM dedicada para OpenHands. Distinguen decisión aceptada y activación pendiente. |
| .03 | Backend y plataforma | Implementar el control de ejecución, reservas de tokens y dinero, interfaz para SW01-07, pausa, aprobación y reanudación. Usar PostgreSQL como autoridad y LiteLLM como control adicional. | .01 y .02 | Dos ejecuciones concurrentes no pueden reservar el mismo saldo. Se bloquean el exceso previsto y cualquier llamada facturable fuera de la política vigente. Un rechazo conserva la pausa. Una aprobación válida permite continuar solo dentro de sus límites. Ante costo incierto se conserva la reserva hasta conciliar. |
| .04 | Backend e integración | Implementar outbox transaccional en PostgreSQL y worker de proyección a MongoDB con event_id único, deduplicación, reintentos y alerta por atraso. | .02 | El cambio y su evento se confirman juntos. Una caída de MongoDB conserva el pendiente. Reiniciar tras escribir en MongoDB y antes de confirmar en PostgreSQL produce un único efecto. |
| .05 | Identidad y backend | Integrar Keycloak OIDC con LLDAP. Validar el token en la API y resolver permisos por organización y proyecto. | .02 | Demostrar login, sincronización de grupos, denegación entre organizaciones, baja de usuario y comportamiento de una sesión abierta. Registrar el tiempo efectivo de revocación y validarlo antes de activar. |
| .06 | DevSecOps | Preparar VM dedicada de Proxmox y sandbox efímero OpenHands. Empezar con una ejecución simultánea y permisos temporales para una rama de Gitea. | .02 y .03 | Demostrar aislamiento del host y servicios internos, salida de red autorizada, límites medidos en el T420, limpieza y recuperación. Mantener desactivada la integración mientras falte evidencia. |
| .07 | QA e integración | Ejecutar un flujo completo con plan, reserva, ejecución interrumpida, decisión humana, reanudación y auditoría. Incluir rechazo, expiración y caída del worker. | .03 a .06 y SW01-07.03–.04 | Las evidencias muestran ejecución autónoma con política vigente y cero invocaciones pagadas sin cobertura, conciliación sin doble cargo interno y continuidad desde el paso guardado. Usar un proveedor simulado para los escenarios de cobro. |
| .08 | Líder técnico y director | Revisar evidencias, pendientes y componentes habilitables. Registrar decisión de cierre. | .07 | Cada criterio tiene evidencia vinculada o queda abierto con responsable. El cierre distingue implementación, prueba en laboratorio y autorización de activación. |

## Arranque y seguimiento

Orden sugerido después del plan y los ADR: comenzar el control de presupuesto y el outbox. La integración de identidad puede avanzar en paralelo si dispone de una asignación propia. Hasta que el control automático esté operativo, el agente registra el consumo y aplica manualmente las mismas pausas. Si no puede determinar o limitar el consumo de una operación, la deja pendiente.

Datos pendientes para el despliegue: moneda y topes por ámbito, ventana diaria, retención del outbox, realm y grupos OIDC, recursos disponibles para la VM, destinos de red y permisos de Gitea. El responsable de cada tarea los registra antes de activar su componente.

**Primera asignación:** agente planificador, SW01-06.01. Entregar el plan versionado y el saldo restante. Si durante la planificación surge un bloqueo de tokens o de costo, guardar el borrador y solicitar la decisión del director.

## Visibilidad de las asignaciones

El tablero compartido de referencia es **Tablero_SW01.html**, con las trece tareas de ambas historias. Al preparar cada asignación, el planificador identifica el responsable, las predecesoras directas, las tareas que habilita y las que pueden ejecutarse en paralelo. Para iniciar se requiere que todas las predecesoras estén completadas y que existan recursos y presupuesto. El tablero inicial se actualiza manualmente. En la integración con el orquestador, el estado debe proceder de sus eventos y mostrar el motivo vigente de cada bloqueo, incluidas las pausas por aprobación.

Después del plan general pueden empezar los ADR y el plan del catálogo en paralelo. El despacho autorizado SW01-07.03 requiere catálogo, reservas e identidad validados. SW01-07.05 y SW01-06.07 pueden solaparse cuando estén listas sus respectivas entradas. Cada historia conserva sus propios criterios de cierre.

## Estado Wait_Agent y despacho autónomo

Registrar una asignación en **Wait_Agent** cuando cualquier predecesora obligatoria del plan carezca de cierre satisfactorio. La unidad en cola es la asignación (ejecución del plan, versión, tarea y agente responsable). Liberar el worker mientras espera. Mostrar al director el estado, el agente asignado, las tareas pendientes con sus responsables y el motivo. Otras ramas del plan pueden avanzar.

Al recibir el cierre confirmado de una predecesora, el orquestador relee todas las dependencias. Si queda alguna abierta, actualiza el motivo y mantiene Wait_Agent. Al completarse la última, revalida la versión del plan, los permisos, la herramienta o modelo, los tokens, el presupuesto y la capacidad disponible. Si cumple, reserva los recursos e inicia la asignación de forma autónoma. Con capacidad temporalmente ocupada, conserva la tarea lista para despacho. Ante una excepción de autorización, aplica la política de alternativas y aprobación de SW01-07. Un fallo o cancelación de la tarea previa conserva el bloqueo con causa visible hasta que se resuelva o se revise el plan.

SW01-06.01 registra las dependencias del plan y comprueba referencias y ciclos antes de activar la cola. SW01-07.04 implementa la espera persistente, la revalidación y la reanudación por evento. Usar una clave única por asignación y una transición atómica para que cierres concurrentes o eventos repetidos produzcan un solo despacho. Tras un reinicio, reconciliar la cola con los estados persistidos.

**Aceptación para SW01-07.05 y SW01-06.07.** Con dos predecesoras, el primer cierre conserva Wait_Agent y muestra la que falta. El último habilita una sola ejecución si sigue autorizada, incluso tras un evento duplicado. Una política revocada durante la espera impide el despacho. Verificar que una tarea independiente progresa mientras otra espera y que un reinicio conserva ambas asignaciones.

## Revisión periódica de la cola

SW01-06.07 debe verificar la recuperación de un evento perdido mediante el scheduler de SW01-07.04. Intervalo inicial configurable de 60 segundos y reevaluación inmediata por evento.

SW01-06.01 entrega el plan en el formato consumido por la vista Backlog de FrameworkAgentic. Para arrancar el MVP, importar las trece asignaciones y dependencias del tablero SW01 como plantilla versionada. Cada ejecución conserva su propio avance. SW01-06.07 verifica que el director y el agente consultan el mismo estado persistido.
