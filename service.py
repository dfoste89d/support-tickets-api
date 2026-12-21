from __future__ import annotations
from models import Ticket, TicketCreate, TicketStatus
from repository import TicketRepository


class TicketNotFound(Exception):
    pass


class DuplicateTicket(Exception):
    pass


class TicketService:
    def __init__(self, repo: TicketRepository):
        self.repo = repo

    def create(self, data: TicketCreate) -> Ticket:
        with self.repo.lock:
            existing = self.repo.find_open_by_email_and_title(
                data.customer_email, data.title
            )
            if existing is not None:
                raise DuplicateTicket(
                    "An open ticket with this email and title already exists"
                )
            return self.repo.add(data)

    def get(self, ticket_id: int) -> Ticket:
        ticket = self.repo.get(ticket_id)
        if ticket is None:
            raise TicketNotFound("Ticket not found")
        return ticket

    def list(self, status: TicketStatus | None = None) -> list[Ticket]:
        tickets = self.repo.list_all()
        if status is not None:
            return [t for t in tickets if t.status == status]
        return tickets

    def update_status(self, ticket_id: int, new_status: TicketStatus) -> Ticket:
        with self.repo.lock:
            ticket = self.repo.get(ticket_id)
            if ticket is None:
                raise TicketNotFound("Ticket not found")
            updated = ticket.model_copy(update={"status": new_status})
            return self.repo.save(updated)