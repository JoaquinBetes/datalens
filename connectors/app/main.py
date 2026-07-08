from fastapi import FastAPI, HTTPException
from app.connectors.mongo import build_mongo_context
from app.models import MongoContextRequest, MongoContextResponse
from app.connectors.sql import build_sql_context
from app.models import SqlContextRequest, SqlContextResponse

app = FastAPI(
    title="DataLens Connectors",
    version="0.1.0",
    description="Conectores que convierten fuentes de datos a contexto LLM-ready.",
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "connectors"}


@app.post("/connectors/sql/context", response_model=SqlContextResponse)
def sql_context(req: SqlContextRequest):
    try:
        return build_sql_context(req.connection_string, req.sample_size)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"No se pudo leer la fuente SQL: {exc}",
        )

@app.post("/connectors/mongo/context", response_model=MongoContextResponse)
def mongo_context(req: MongoContextRequest):
    try:
        return build_mongo_context(req.connection_string, req.database, req.sample_size)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"No se pudo leer la fuente Mongo: {exc}",
        )