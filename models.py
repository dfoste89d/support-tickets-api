from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=10)
    priority:Literal["low", "medium", "high"] = "medium"

class Ticket(TicketCreate):
    id: int
    status: Literal["open", "in_progress", "closed"] = "open"
    created_at: datetime

