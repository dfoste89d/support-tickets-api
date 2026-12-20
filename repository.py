from __future__ import annotations
from datetime import datetime, timezone
from itertools import count
from threading import Lock

from models import Ticket, TicketCreate


class TicketRepository:
    def __init__(self):
        self._tickets: dict[int, Ticket] = {}
        self._ids = count(1)
        self._keys: dict[str, tuple[TicketCreate, Ticket]] = {}
        self.lock = Lock()

    def add(self, data: TicketCreate) -> Ticket:
        ticket = Ticket(
            id=next(self._ids),
            status="open",
            created_at=datetime.now(timezone.utc),
            **data.model_dump(),
        )
        self._tickets[ticket.id] = ticket
        return ticket

    def get(self, ticket_id: int) -> Ticket | None:
        return self._tickets.get(ticket_id)

    def list_all(self) -> list[Ticket]:
        return list(self._tickets.values())

    def find_open_by_email_and_title(self, email: str, title: str) -> Ticket | None:
        email_lower = email.lower()
        title_lower = title.lower()
        for ticket in self._tickets.values():
            if (
                ticket.status == "open"
                and ticket.customer_email.lower() == email_lower
                and ticket.title.lower() == title_lower
            ):
                return ticket
        return None

    def save(self, ticket: Ticket) -> Ticket:
        self._tickets[ticket.id] = ticket
        return ticket

    def delete(self, ticket_id: int) -> None:
        del self._tickets[ticket_id]

    def get_key(self, key: str) -> tuple[TicketCreate, Ticket] | None:
        return self._keys.get(key)

    def save_key(self, key: str, data: TicketCreate, ticket: Ticket) -> None:
        self._keys[key] = (data, ticket)