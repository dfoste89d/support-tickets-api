from __future__ import annotations

from typing import Optional
from models import Ticket, TicketCreate, TicketStatus, TicketUpdate
from fastapi import APIRouter, Depends, Query, status
from models import Ticket, TicketCreate, TicketStatus
from service import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])


def get_service() -> TicketService:
    # Overridden in main.py with the real shared service instance
    raise NotImplementedError("TicketService dependency not configured")


@router.post("", response_model=Ticket, status_code=status.HTTP_201_CREATED)
def create_ticket(
    data: TicketCreate,
    service: TicketService = Depends(get_service),
) -> Ticket:
    return service.create(data)


@router.get("/{ticket_id}", response_model=Ticket)
def get_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_service),
) -> Ticket:
    return service.get(ticket_id)


@router.get("", response_model=list[Ticket])
def list_tickets(
    ticket_status: Optional[TicketStatus] = Query(default=None, alias="status"),
    service: TicketService = Depends(get_service),
) -> list[Ticket]:
    return service.list(status=ticket_status)

@router.patch("/{ticket_id}", response_model=Ticket)
def update_ticket_status(
    ticket_id: int,
    data: TicketUpdate,
    service: TicketService = Depends(get_service),
) -> Ticket:
    return service.update_status(ticket_id, data.status)