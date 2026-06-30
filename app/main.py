from datetime import datetime, timezone
from bson import ObjectId
from fastapi import FastAPI, HTTPException, Query
from app.db import get_collection, get_client
from app.models import NoteCreate, NoteOut, NoteUpdate
from app.settings import settings

app = FastAPI(title=settings.app_name)


def serialize_note(doc: dict) -> dict:
    return {
        "id": str(doc["_id"]),
        "title": doc["title"],
        "content": doc["content"],
        "tags": doc.get("tags", []),
        "archived": doc.get("archived", False),
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }


@app.on_event("startup")
async def startup():
    client = get_client()
    await client.admin.command("ping")
    collection = get_collection()
    await collection.create_index("title")
    await collection.create_index("archived")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post(f"{settings.api_prefix}/notes", response_model=NoteOut, status_code=201)
async def create_note(payload: NoteCreate):
    now = datetime.now(timezone.utc)
    doc = {
        "title": payload.title,
        "content": payload.content,
        "tags": payload.tags,
        "archived": False,
        "created_at": now,
        "updated_at": now,
    }
    collection = get_collection()
    result = await collection.insert_one(doc)
    saved = await collection.find_one({"_id": result.inserted_id})
    return serialize_note(saved)


@app.get(f"{settings.api_prefix}/notes", response_model=list[NoteOut])
async def list_notes(
    archived: bool | None = None,
    tag: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
):
    query = {}
    if archived is not None:
        query["archived"] = archived
    if tag:
        query["tags"] = tag

    collection = get_collection()
    cursor = collection.find(query).sort("created_at", -1).limit(limit)
    result = []
    async for doc in cursor:
        result.append(serialize_note(doc))
    return result


@app.get(f"{settings.api_prefix}/notes/{{note_id}}", response_model=NoteOut)
async def get_note(note_id: str):
    if not ObjectId.is_valid(note_id):
        raise HTTPException(status_code=400, detail="Invalid note id")

    collection = get_collection()
    doc = await collection.find_one({"_id": ObjectId(note_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Note not found")
    return serialize_note(doc)


@app.patch(f"{settings.api_prefix}/notes/{{note_id}}", response_model=NoteOut)
async def update_note(note_id: str, payload: NoteUpdate):
    if not ObjectId.is_valid(note_id):
        raise HTTPException(status_code=400, detail="Invalid note id")

    update_data = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    update_data["updated_at"] = datetime.now(timezone.utc)

    collection = get_collection()
    result = await collection.update_one({"_id": ObjectId(note_id)}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")

    doc = await collection.find_one({"_id": ObjectId(note_id)})
    return serialize_note(doc)


@app.delete(f"{settings.api_prefix}/notes/{{note_id}}", status_code=204)
async def delete_note(note_id: str):
    if not ObjectId.is_valid(note_id):
        raise HTTPException(status_code=400, detail="Invalid note id")

    collection = get_collection()
    result = await collection.delete_one({"_id": ObjectId(note_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")
    return None
