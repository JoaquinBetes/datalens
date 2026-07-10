# DataLens

![CI](https://github.com/JoaquinBetes/datalens/actions/workflows/ci.yml/badge.svg)

> Convertidor universal de fuentes de datos a **contexto listo para LLM**. Apuntás a una base SQL o Mongo y te devuelve su estructura inferida + una muestra representativa, optimizada en tokens.

## El problema

Para que un LLM "entienda" tus datos, hoy tenés que escribir a mano el código que convierte cada fuente a texto legible. Mandarle el dump crudo es carísimo en tokens, y encima el modelo no capta mejor la estructura. **DataLens generaliza eso**: le apuntás a una fuente y devuelve una representación compacta (schema + muestra), minimizando tokens.

## Arquitectura

```mermaid
flowchart LR
    Client(["Cliente"]) -->|"API key"| GW["NestJS Gateway :3000<br/>auth · config · orquesta"]
    GW <-->|HTTP| CN["FastAPI Connectors :8000<br/>introspección · resumen"]
    GW --> APPDB[("Postgres · datalens_app<br/>users, sources")]
    CN --> SQLDB[("Postgres · datalens_demo")]
    CN --> MONGO[("MongoDB · datalens_demo")]
```

- **Gateway (NestJS)**: la única puerta pública. Autentica por API key, guarda las fuentes de cada usuario en Postgres y orquesta las llamadas a los conectores.
- **Connectors (FastAPI)**: introspecciona cada fuente e infiere su estructura. SQL con SQLAlchemy, Mongo con pymongo.
- El cliente nunca le habla a FastAPI directamente.

## Stack

| Capa | Tecnología |
|------|-----------|
| Gateway / API pública | NestJS (TypeScript), TypeORM |
| Conectores / datos | FastAPI (Python), SQLAlchemy, pymongo |
| Persistencia | PostgreSQL |
| Fuente NoSQL de ejemplo | MongoDB |
| Orquestación | Docker Compose |
| CI | GitHub Actions (lint · test · build) |

## Quickstart

Requisito: Docker.

```bash
git clone https://github.com/JoaquinBetes/datalens.git
cd datalens
cp .env.example .env            # credenciales de demo
docker compose up -d --build    # 4 servicios + datos dummy ya cargados
```

Creá un usuario de demo (una API key):

```bash
docker exec datalens-postgres psql -U datalens -d datalens_app \
  -c "INSERT INTO users (name, api_key) VALUES ('Demo', 'demo-key-123');"
```

Registrá una fuente y pedí su contexto:

```bash
# Registrar la base SQL de demo
curl -X POST http://localhost:3000/sources \
  -H "x-api-key: demo-key-123" -H "Content-Type: application/json" \
  -d '{"name":"Demo SQL","type":"sql","connectionString":"postgresql://datalens:datalens_dev_pw@postgres:5432/datalens_demo"}'

# Obtener el contexto LLM-ready (+ ahorro de tokens)
curl http://localhost:3000/sources/1/context -H "x-api-key: demo-key-123"
```

## API

Todas las rutas requieren el header `x-api-key`.

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/sources` | Registra una fuente: `{name, type: "sql"\|"mongo", connectionString, database?}` |
| `GET` | `/sources` | Lista tus fuentes |
| `GET` | `/sources/:id/context` | Devuelve el contexto LLM-ready + estadísticas de tokens |

Ejemplo de respuesta de `/sources/:id/context`:

```json
{
  "source_type": "sql",
  "dialect": "postgresql",
  "tables": [ "..." ],
  "text": "# Fuente SQL · dialecto: postgresql\n## customers (5005 filas)\n...",
  "token_stats": {
    "raw_tokens_estimate": 1100000,
    "context_tokens": 180,
    "saved_tokens": 1099820,
    "saved_pct": 99.9
  }
}
```

## Cómo funciona

- **Inferencia de schema.** En SQL se lee del catálogo (tablas, columnas, PKs, relaciones). En Mongo, que no tiene schema, se **infiere** muestreando documentos: detecta campos opcionales y tipos mezclados (ej. `amount: int|string · 2/5`).
- **Ahorro de tokens.** En vez del dump completo, DataLens manda schema + muestra representativa. El tamaño del dump crudo se **estima por extrapolación** (tokens por fila × total de filas), sin bajar todos los datos. En la demo: **~99.9% menos tokens**.

## Desarrollo local (sin Docker)

Con 3 terminales:

```bash
# 1) Bases de datos
docker compose up -d postgres mongo

# 2) Connectors (FastAPI)  ·  puerto 8000
cd connectors
python -m venv .venv && .venv/Scripts/activate   # Linux/Mac: .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 3) Gateway (NestJS)  ·  puerto 3000
cd gateway
npm install
npm run start:dev
```

Tests:

```bash
cd gateway && npm test              # Jest
cd connectors && python -m pytest   # Pytest
```

## Estructura

```
datalens/
├── gateway/                 # NestJS: API pública, auth, persistencia
├── connectors/              # FastAPI: conectores SQL y Mongo
├── db/                      # seeds de Postgres y Mongo
├── docker-compose.yml
└── .github/workflows/ci.yml
```