from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(default="", max_length=5000)
    tags: list[str] = Field(default_factory=list)


class NoteUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    content: Optional[str] = Field(default=None, max_length=5000)
    tags: Optional[list[str]] = None
    archived: Optional[bool] = None


class NoteOut(BaseModel):
    id: str
    title: str
    content: str
    tags: list[str]
    archived: bool
    created_at: datetime
    updated_at: datetime
