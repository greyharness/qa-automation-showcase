import pytest

pytest_plugins = ["verdict"]

from api.booker_client import BookerClient
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

# Public demo credentials published on the practice sites themselves.
SAUCE_PASSWORD = "secret_sauce"
BOOKER_ADMIN = ("admin", "password123")


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def inventory(login_page, page) -> InventoryPage:
    login_page.login("standard_user", SAUCE_PASSWORD)
    return InventoryPage(page)


@pytest.fixture(scope="session")
def booker() -> BookerClient:
    return BookerClient()


@pytest.fixture(scope="session")
def token(booker) -> str:
    resp = booker.auth(*BOOKER_ADMIN)
    assert resp.status_code == 200
    return resp.json()["token"]


@pytest.fixture
def booking_payload() -> dict:
    return {
        "firstname": "Test",
        "lastname": "Automation",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {"checkin": "2027-01-10", "checkout": "2027-01-14"},
        "additionalneeds": "Breakfast",
    }


@pytest.fixture
def booking_id(booker, booking_payload, token):
    """Create a booking for one test and clean it up afterwards."""
    resp = booker.create_booking(booking_payload)
    assert resp.status_code == 200
    bid = resp.json()["bookingid"]
    yield bid
    booker.delete_booking(bid, token)
