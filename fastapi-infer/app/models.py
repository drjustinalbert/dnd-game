from typing import Optional
from sqlmodel import SQLModel, Field


class NPC(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    dialogue: str
