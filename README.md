# Integración continua

Aplicación de noticias (Flask + PostgreSQL + Angular) que corre con Docker Compose.

## Pipelines

| Herramienta | Archivos | Qué hace |
|---|---|---|
| GitHub Actions | `.github/workflows/ci.yml` | Construye la imagen, levanta la app con Docker Compose y comprueba que responde. |
| Jenkins | `Jenkinsfile` | Compila el frontend, construye la imagen y prueba la app contra PostgreSQL. |
| Travis CI | `.travis.yml` | Compila el frontend Angular y revisa la sintaxis del backend. |
| CodeShip Pro | `codeship-services.yml`, `codeship-steps.yml`, `ci/smoke_test.py` | Construye la imagen, verifica que la app carga y corre una prueba de humo contra la API y la base de datos. |

### CodeShip Pro

- `codeship-services.yml` define los contenedores: `db` (PostgreSQL con `database/init.sql`), `web` (la app) y `pruebas` (Python para correr las pruebas).
- `codeship-steps.yml` define los pasos, que se ejecutan en orden en cada push:
  1. `verificar_imagen`: construye la imagen de `web` y comprueba que la app carga.
  2. `prueba_de_humo`: levanta `db` y `web` y ejecuta `ci/smoke_test.py`, que revisa la página principal, el listado de noticias y la creación de usuarios.

> **Nota:** CloudBees dio de baja CodeShip el 31 de enero de 2026, así que este pipeline ya no se puede ejecutar en su plataforma. Los mismos pasos se pueden probar en local con Docker:
>
> ```bash
> { echo "services:"; grep -v '^  cached:' codeship-services.yml | sed 's/^/  /'; } > /tmp/codeship-compose.yml
> docker compose -p codeship-local --project-directory . -f /tmp/codeship-compose.yml run --rm --build web python -c "import app"
> docker compose -p codeship-local --project-directory . -f /tmp/codeship-compose.yml run --rm pruebas python /ci/smoke_test.py
> docker compose -p codeship-local --project-directory . -f /tmp/codeship-compose.yml down -v
> ```

## Correr la app en local

```bash
cp .env.example .env   # y cambia las claves
docker compose up -d --build
```

La app queda en http://localhost:5000.
