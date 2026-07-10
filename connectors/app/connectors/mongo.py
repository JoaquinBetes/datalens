import json
from datetime import datetime
from app.tokens import estimate_tokens, token_savings
from pymongo import MongoClient


def _type_name(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"          
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "string"
    if isinstance(value, datetime):
        return "date"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__

def _walk(doc: dict, prefix: str, fields: dict) -> None:
    for key, value in doc.items():
        path = f"{prefix}{key}"
        entry = fields.setdefault(path, {"types": set(), "count": 0})
        entry["types"].add(_type_name(value))
        entry["count"] += 1
        if isinstance(value, dict):
            _walk(value, path + ".", fields)

def build_mongo_context(connection_string: str, database: str, sample_size: int = 20) -> dict:
    client = MongoClient(connection_string, serverSelectionTimeoutMS=3000)
    try:
        db = client[database]
        collections = []

        for coll_name in db.list_collection_names():
            coll = db[coll_name]
            total = coll.estimated_document_count()
            docs = list(coll.aggregate([{"$sample": {"size": sample_size}}]))

            fields_acc: dict = {}
            for doc in docs:
                _walk(doc, "", fields_acc)

            fields = [
                {
                    "name": name,
                    "types": sorted(info["types"]),
                    "presence": f"{info['count']}/{len(docs)}",
                }
                for name, info in fields_acc.items()
            ]

            sample_documents = json.loads(
                json.dumps(docs[:3], default=str, ensure_ascii=False)
            )

            collections.append({
                "name": coll_name,
                "document_count": total,
                "sampled": len(docs),
                "fields": fields,
                "sample_documents": sample_documents,
            })

        context = {
            "source_type": "mongo",
            "database": database,
            "collections": collections,
        }
        context["text"] = _render_text(context)
        context["token_stats"] = _token_stats(context)
        return context
    finally:
        client.close()

def _render_text(context: dict) -> str:
    lines = [f"# Fuente Mongo · base: {context['database']}"]
    for c in context["collections"]:
        lines.append(f"\n## {c['name']}  ({c['document_count']} docs · muestra {c['sampled']})")
        lines.append("campos (nombre: tipos · presencia):")
        for f in c["fields"]:
            types = "|".join(f["types"])
            lines.append(f"  - {f['name']}: {types} · {f['presence']}")
    return "\n".join(lines)

def _token_stats(context: dict) -> dict:
    raw = 0
    for c in context["collections"]:
        sample = c["sample_documents"]
        if sample and c["document_count"]:
            per_doc = estimate_tokens(json.dumps(sample, ensure_ascii=False)) / len(sample)
            raw += round(per_doc * c["document_count"])
    return token_savings(raw, estimate_tokens(context["text"]))