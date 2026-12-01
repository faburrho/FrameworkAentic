# Diseño de OpenHands

OpenHands se evalúa como adaptador de [CodingAgentPort](../services/platform-api/src/aic/ports/execution.py). El SDK permite seleccionar herramientas y ejecutar sesiones. Agent Server permite operar un workspace aislado desde otro servicio mediante su API. La interfaz Python o REST, la versión y la licencia aplicable quedan por validar en la PoC. [SDK oficial de OpenHands](https://github.com/OpenHands/software-agent-sdk/)

~~~mermaid
flowchart LR
    W[Worker] --> A[Adaptador CodingAgentPort]
    A --> S[Agent Server privado]
    S --> X[Workspace efímero]
    S --> M[Gateway de modelos]
    A --> E[Diff y evidencia]
    E --> C[Validación CI]
    C --> R[PR para revisión humana]
~~~

| Capacidad propuesta | Límite |
| --- | --- |
| Lectura y búsqueda | Repositorio autorizado, anclado al commit base. |
| Edición | Archivos dentro del workspace asignado. |
| Comandos | Compilación, pruebas y lint dentro del sandbox y del presupuesto de recursos. |
| Modelo | Gateway autorizado; consumo facturable con aprobación diaria y reserva previa. |
| Git y PR | El integrador publica la rama de trabajo y el PR con credenciales acotadas. La revisión y el merge corresponden a una persona autorizada. |

Cada ejecución recibe identidad de tenant, tarea, repositorio, commit base, criterios, herramientas, perfil de sandbox y timeout. Devuelve estado, diff o referencia al commit, artefactos, modelo efectivo y uso medido. El costo desconocido se conserva como desconocido.

El workspace se descarta después de exportar evidencias. Debe limitar CPU, memoria, disco y duración, y usar una lista explícita de destinos de red. El Agent Server permanece en red privada, sin Docker socket del host ni credenciales administrativas. Ante cancelación o timeout, el adaptador cancela la sesión, registra el resultado disponible y libera el workspace.

**PoC de aceptación.** En un repositorio sintético, aplicar un cambio pequeño, ejecutar pruebas y recuperar un diff con el commit base. Verificar el rechazo de archivos fuera del workspace, el alcance de credenciales, la cancelación y la limpieza. La salida es un conjunto de evidencias revisables.
