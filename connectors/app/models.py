from pydantic import BaseModel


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
    text: str  # la representación compacta lista para el prompt