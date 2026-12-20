from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from repository import TicketRepository
from routes import get_service, router
from service import DuplicateTicket, TicketNotFound, TicketService

app = FastAPI(title="Support Tickets API")

repo = TicketRepository()
service = TicketService(repo)


def provide_service() -> TicketService:
    return service


app.dependency_overrides[get_service] = provide_service


@app.exception_handler(TicketNotFound)
def handle_ticket_not_found(request: Request, exc: TicketNotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(DuplicateTicket)
def handle_duplicate_ticket(request: Request, exc: DuplicateTicket) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


app.include_router(router)