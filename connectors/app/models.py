from pydantic import BaseModel


class TokenStats(BaseModel):
    raw_tokens_estimate: int
    context_tokens: int
    saved_tokens: int
    saved_pct: float


# ---- SQL ----
class SqlContextRequest(BaseModel):
    connection_string: str
    sample_size: int = 3


class ColumnInfo(BaseModel):
    name: str
    type: str
    nullable: bool
    primary_key: bool = False


class ForeignKeyInfo(BaseModel):
    column: str
    references: str  # formato "tabla.columna"


class TableContext(BaseModel):
    name: str
    columns: list[ColumnInfo]
    foreign_keys: list[ForeignKeyInfo]
    row_count: int
    sample_rows: list[dict]


class SqlContextResponse(BaseModel):
    source_type: str = "sql"
    dialect: str
    tables: list[TableContext]
    text: str
    token_stats: TokenStats


# ---- Mongo ----
class FieldInfo(BaseModel):
    name: str
    types: list[str]
    presence: str  # ej. "4/5" -> apareció en 4 de 5 documentos muestreados


class CollectionContext(BaseModel):
    name: str
    document_count: int
    sampled: int
    fields: list[FieldInfo]
    sample_documents: list[dict]


class MongoContextRequest(BaseModel):
    connection_string: str
    database: str
    sample_size: int = 20


class MongoContextResponse(BaseModel):
    source_type: str = "mongo"
    database: str
    collections: list[CollectionContext]
    text: str
    token_stats: TokenStats