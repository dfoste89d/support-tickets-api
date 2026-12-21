from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

TicketPriority = Literal["low", "medium", "high", "urgent"]
TicketStatus = Literal["open", "closed"]


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=1000)
    priority: TicketPriority = "medium"
    customer_email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Ticket(TicketCreate):
    id: int
    status: TicketStatus = "open"
    created_at: datetime

class TicketUpdate(BaseModel):
    status: TicketStatus