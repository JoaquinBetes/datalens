import json
from app.tokens import estimate_tokens, token_savings

from sqlalchemy import create_engine, inspect, text


def _normalize_url(connection_string: str) -> str:
    """Forzamos el driver psycopg (v3) sin importar cómo venga la URL."""
    if connection_string.startswith("postgres://"):
        return connection_string.replace("postgres://", "postgresql+psycopg://", 1)
    if connection_string.startswith("postgresql://"):
        return connection_string.replace("postgresql://", "postgresql+psycopg://", 1)
    return connection_string


def build_sql_context(connection_string: str, sample_size: int = 3) -> dict:
    engine = create_engine(_normalize_url(connection_string))
    try:
        inspector = inspect(engine)
        preparer = engine.dialect.identifier_preparer  # cita nombres según el motor
        tables = []

        with engine.connect() as conn:
            for table_name in inspector.get_table_names():
                pk_cols = set(
                    inspector.get_pk_constraint(table_name).get("constrained_columns") or []
                )

                columns = [
                    {
                        "name": col["name"],
                        "type": str(col["type"]),
                        "nullable": col["nullable"],
                        "primary_key": col["name"] in pk_cols,
                    }
                    for col in inspector.get_columns(table_name)
                ]

                foreign_keys = []
                for fk in inspector.get_foreign_keys(table_name):
                    for local_col, remote_col in zip(
                        fk["constrained_columns"], fk["referred_columns"]
                    ):
                        foreign_keys.append({
                            "column": local_col,
                            "references": f"{fk['referred_table']}.{remote_col}",
                        })

                quoted = preparer.quote(table_name)
                row_count = conn.execute(text(f"SELECT COUNT(*) FROM {quoted}")).scalar_one()
                rows = (
                    conn.execute(text(f"SELECT * FROM {quoted} LIMIT :n"), {"n": sample_size})
                    .mappings()
                    .all()
                )
                # Serializamos fechas/decimales a string para que salga como JSON limpio
                sample_rows = json.loads(
                    json.dumps([dict(r) for r in rows], default=str, ensure_ascii=False)
                )

                tables.append({
                    "name": table_name,
                    "columns": columns,
                    "foreign_keys": foreign_keys,
                    "row_count": row_count,
                    "sample_rows": sample_rows,
                })

        context = {
            "source_type": "sql",
            "dialect": engine.dialect.name,
            "tables": tables,
        }
        context["text"] = _render_text(context)
        context["token_stats"] = _token_stats(context)
        return context
    finally:
        engine.dispose()


def _render_text(context: dict) -> str:
    """Representación compacta, lista para pegar en un prompt."""
    lines = [f"# Fuente SQL · dialecto: {context['dialect']}"]
    for t in context["tables"]:
        cols = []
        for c in t["columns"]:
            flags = ""
            if c["primary_key"]:
                flags += " [pk]"
            if not c["nullable"]:
                flags += " [not null]"
            cols.append(f"{c['name']} {c['type']}{flags}")
        lines.append(f"\n## {t['name']}  ({t['row_count']} filas)")
        lines.append("columnas: " + "; ".join(cols))
        if t["foreign_keys"]:
            rels = "; ".join(
                f"{fk['column']} -> {fk['references']}" for fk in t["foreign_keys"]
            )
            lines.append("relaciones: " + rels)
        if t["sample_rows"]:
            lines.append("muestra:")
            for row in t["sample_rows"]:
                lines.append("  - " + json.dumps(row, ensure_ascii=False))
    return "\n".join(lines)

def _token_stats(context: dict) -> dict:
    raw = 0
    for t in context["tables"]:
        sample = t["sample_rows"]
        if sample and t["row_count"]:
            per_row = estimate_tokens(json.dumps(sample, ensure_ascii=False)) / len(sample)
            raw += round(per_row * t["row_count"])
    return token_savings(raw, estimate_tokens(context["text"]))