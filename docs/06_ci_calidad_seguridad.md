# CI de calidad y seguridad

GitHub Actions y Gitea Actions ejecutan `bash scripts/ci/quality.sh` en cada push y pull request. El runner requiere Linux, Bash, Git, curl, Python 3.12 y Node 22. Configura el runner de Gitea con la etiqueta `ubuntu-latest` y soporte para `actions/upload-artifact@v4`.

El job **Validar calidad y seguridad** comprueba Ruff, mypy, TypeScript, pruebas de dominio, OpenAPI, JSON Schema, secretos en el historial Git y dependencias Python y npm. Python falla ante cualquier vulnerabilidad informada y npm falla desde severidad alta. Los logs, el SHA y las versiones se publican como artefacto incluso si falla alguna comprobación.

En Gitea, habilita Actions y configura **Validar calidad y seguridad** como comprobación obligatoria en las ramas protegidas. En GitHub, configura el mismo job en el ruleset de las ramas protegidas. La ubicación del repositorio y el runner de Gitea siguen pendientes de confirmación.
