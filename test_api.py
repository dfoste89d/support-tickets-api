from fastapi.testclient import TestClient

from main import app, provide_service
from repository import TicketRepository
from routes import get_service
from service import TicketService


def make_client() -> TestClient:
    # Each test gets a brand-new, empty repository and service
    repo = TicketRepository()
    service = TicketService(repo)

    def override_get_service() -> TicketService:
        return service

    app.dependency_overrides[get_service] = override_get_service
    return TestClient(app)


def test_create_ticket():
    client = make_client()
    response = client.post(
        "/tickets",
        json={
            "title": "Cannot log in",
            "description": "Password reset link did not arrive",
            "priority": "high",
            "customer_email": "sara@example.com",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["status"] == "open"
    assert data["customer_email"] == "sara@example.com"


def test_duplicate_ticket_returns_409():
    client = make_client()
    payload = {
        "title": "Cannot log in",
        "description": "First try",
        "priority": "high",
        "customer_email": "sara@example.com",
    }
    first = client.post("/tickets", json=payload)
    assert first.status_code == 201

    # Same email and title, different capitalization
    second = client.post(
        "/tickets",
        json={
            "title": "CANNOT LOG IN",
            "description": "Second try",
            "priority": "low",
            "customer_email": "Sara@Example.com",
        },
    )
    assert second.status_code == 409


def test_get_ticket_and_not_found():
    client = make_client()
    client.post(
        "/tickets",
        json={
            "title": "Broken checkout",
            "customer_email": "bob@example.com",
        },
    )

    found = client.get("/tickets/1")
    assert found.status_code == 200
    assert found.json()["title"] == "Broken checkout"

    missing = client.get("/tickets/999")
    assert missing.status_code == 404


def test_list_tickets_with_status_filter():
    client = make_client()
    client.post(
        "/tickets",
        json={"title": "First issue", "customer_email": "a@example.com"},
    )
    client.post(
        "/tickets",
        json={"title": "Second issue", "customer_email": "b@example.com"},
    )

    all_tickets = client.get("/tickets")
    assert all_tickets.status_code == 200
    assert len(all_tickets.json()) == 2

    open_tickets = client.get("/tickets?status=open")
    assert open_tickets.status_code == 200
    assert len(open_tickets.json()) == 2

    closed_tickets = client.get("/tickets?status=closed")
    assert closed_tickets.status_code == 200
    assert len(closed_tickets.json()) == 0

def test_close_ticket_allows_recreating_same_email_and_title():
    client = make_client()
    payload = {
        "title": "Cannot log in",
        "customer_email": "sara@example.com",
    }
    first = client.post("/tickets", json=payload)
    assert first.status_code == 201
    ticket_id = first.json()["id"]

    closed = client.patch(f"/tickets/{ticket_id}", json={"status": "closed"})
    assert closed.status_code == 200
    assert closed.json()["status"] == "closed"

    second = client.post("/tickets", json=payload)
    assert second.status_code == 201
    assert second.json()["id"] != ticket_id