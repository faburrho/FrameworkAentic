# SW01-07 · Autorización autónoma de herramientas

**Proyecto:** FrameworkAgentic / AitomationCore. **Estado:** pendiente de implementación. **Responsable:** equipo de plataforma. **Consumidor:** agente ejecutor.

Como director, quiero autorizar operaciones por proyecto, rol y presupuesto para que el agente elija y ejecute la opción apta de menor costo y me consulte únicamente cuando necesite una excepción. El resultado observable es que una ejecución preautorizada, incluso la primera del día para esa herramienta, termina con evidencia de su autorización y consumo sin una consulta humana adicional.

## Dependencias y primera entrega

El agente planificador comienza después del plan general SW01-06.01. Puede diseñar el catálogo en paralelo al desarrollo del ledger de SW01-06.03. El despacho real depende del ledger y de una identidad de ejecución validada. SW01-06.07 consume este componente en la prueba integral.

## Catálogo de herramientas y autorización automática

PostgreSQL conserva las políticas y reservas. El agente consulta el catálogo a través del servicio de ejecución. Solo el director o un administrador delegado puede activar políticas o elevar límites. El agente puede proponer nuevas entradas. El ejecutor comprueba la política justo antes de llamar a la herramienta, incluidos reintentos y cambios de proveedor.

| Tabla propuesta | Datos principales | Uso |
|---|---|---|
| herramientas | ID, proveedor, versión, operación, destino permitido, estado, clase de costo | Distinguir acciones como leer Gitea y publicar cambios. Clasificar como gratuita, gratuita con cuota o de bajo costo. |
| politicas_herramienta | ID y versión, herramienta y operación, organización, proyecto, rol, datos permitidos, tope por llamada, moneda, cuota, concurrencia, vigencia y aprobador | Definir qué puede ejecutar el agente por sí mismo. Conservar historial de cambios y permitir revocación inmediata para nuevas llamadas. |
| tarifas_cuotas | Proveedor, unidad, precio, moneda, franquicia restante, fin de ventana y vigencia de la tarifa | Calcular el máximo facturable. Una franquicia agotada exige una política paga válida para continuar por esa ruta. |
| ejecuciones_herramienta | ID de solicitud único, tarea, política aplicada, decisión y motivo, reserva vinculada, consumo real y estado | Auditar ejecución y conciliación. Reutilizar las reservas del ledger de .03 y contabilizar conjuntamente el gasto de herramientas y modelos. |

**Flujo de decisión.**
el agente registra su plan en base de datos y hay campo de estados iniciado, aprobado, desaprobado, finalizado, autonomo, Si el estado es  autonomo es debido que paso las validaciones en base de datos diseñar la tabla ejemplo: motor de prompts,
 Verificar herramienta es free configurada en otra tabla de tools.

**Cuando una ruta falla la validación**, intentar automáticamente otra herramienta ya autorizada que cumpla el mismo objetivo y las restricciones de datos. Si ninguna sirve, guardar avance y pedir la decisión concreta que falta. Una operación prohibida por permisos se bloquea. Una tarifa vencida, un costo máximo desconocido o un saldo insuficiente impiden el despacho por esa ruta. El director puede preautorizar de una vez el conjunto de herramientas de bajo costo para el día. Dentro de esa autorización el agente decide cuándo usarlas. Sin un monto aprobado, el tope facturable efectivo es cero.

| Entrada inicial propuesta | Operaciones cubiertas tras validar instalación y permisos | Límite |
|---|---|---|
| Git y utilidades locales | Inventario, diferencias y lectura del checkout de trabajo | Directorio del proyecto y operaciones declaradas |
| Gitea propio | Leer el repositorio asignado | Credencial de lectura y repositorio específico |
| Ollama con Qwen local | Clasificación y extracción con modelo instalado | Tokens asignados, contexto admitido y concurrencia del host |
| API externa de bajo costo | Únicamente la operación y el proveedor aprobados | Tarifa vigente, costo máximo por llamada y saldo diario reservado |

**Trabajo por subtarea**

ID,Responsable, Entrega y perfil de modelo

SW01-07.01
Planificador
Antes de implementar, inventariar adaptadores y scripts con Git y, si aporta valor, Qwen local. Elaborar con perfil High el contrato de autorización, cambios, dependencias, pruebas y recuperación. Por paso registrar modelo real disponible, tokens de entrada/salida, costo máximo y saldo.

SW01-07.02

Backend
Crear migraciones y operaciones para registrar, activar, consultar y revocar políticas versionadas. Crear entradas iniciales como propuestas. Perfil Medium para implementar y High para revisar permisos.

SW01-07.03

Plataforma
Integrar la decisión con el ledger existente y el ejecutor antes de cada despacho. Usar High para concurrencia y recuperación, Medium para adaptadores. Persistir el motivo y la clave de idempotencia.

SW01-07.04

Orquestación
Entregar la vista Backlog y el servicio de toma de asignaciones descritos abajo. Resolver alternativas permitidas, guardar punto de reanudación y presentar al director herramienta, motivo y vigencia solicitada. Revalidar al reanudar. Perfil Medium.

SW01-07.05
QA
Ejecutar los escenarios siguientes con proveedor simulado, registrar llamadas observadas y movimientos del ledger. Usar el runner para las pruebas y High solo para analizar fallos de integración complejos.

## Contrato de ejecución

El ejecutor recibe identidad validada, tarea, operación, destino, clasificación de datos, unidades máximas y clave de solicitud. Deriva el proyecto desde el contexto autorizado. Devuelve decisión, motivo, versión de política, reserva cuando corresponda y punto de reanudación. Solo la decisión de permitir habilita el adaptador. Una prohibición de permisos se aplica también al objetivo de cualquier alternativa. El agente carece de permisos para aprobar sus propias excepciones.

## Criterios verificables

| Escenario | Resultado esperado |
|---|---|
| Primera lectura gratuita de Gitea permitida | Una llamada al repositorio autorizado, cero solicitudes humanas y registro de política. |
| API paga dentro de autorización diaria, tope por llamada y saldo | Reserva previa, un despacho, conciliación y cero solicitudes humanas. |
| Dos llamadas concurren por el último saldo | Solo se despacha la que consigue reservar. Saldo disponible nunca negativo. |
| Cuota gratuita agotada o tarifa vencida | Se usa una alternativa autorizada compatible. Si ninguna sirve, se guarda el avance y se solicita la decisión pendiente antes de generar gasto. |
| Reserva de tokens superior al saldo de la tarea | Se replantea dentro del saldo o se solicita ampliación antes de invocar el modelo. La ampliación respeta el saldo diario de la fábrica. |
| Política revocada desde la planificación o destino fuera de alcance | Cero llamadas por la ruta bloqueada. La auditoría identifica el motivo. |
| Reintento tras respuesta incierta | Se consulta el estado de la solicitud original y se mantiene su reserva hasta conciliar. El reintento no duplica el efecto ni el cargo interno. |
| Excepción aprobada, vencida o rechazada | Solo se reanuda con aprobación válida, alcance coincidente y saldo suficiente. La aprobación queda vinculada a la ejecución. |

**Cierre:** migraciones versionadas, catálogo consultable, integración con el ledger, evidencia de los ocho escenarios y trazabilidad de una ejecución gratuita y otra de pago simulado. La activación de gasto real requiere proveedor, tarifa, moneda y tope diario aprobados.
