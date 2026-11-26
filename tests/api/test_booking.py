import pytest
from jsonschema import validate

pytestmark = pytest.mark.api

BOOKING_SCHEMA = {
    "type": "object",
    "required": ["firstname", "lastname", "totalprice", "depositpaid", "bookingdates"],
    "properties": {
        "firstname": {"type": "string"},
        "lastname": {"type": "string"},
        "totalprice": {"type": "integer"},
        "depositpaid": {"type": "boolean"},
        "bookingdates": {
            "type": "object",
            "required": ["checkin", "checkout"],
            "properties": {"checkin": {"type": "string"}, "checkout": {"type": "string"}},
        },
        "additionalneeds": {"type": "string"},
    },
}


@pytest.mark.smoke
def test_create_then_read_booking(booker, booking_id, booking_payload):
    resp = booker.get_booking(booking_id)
    assert resp.status_code == 200
    body = resp.json()
    validate(body, BOOKING_SCHEMA)
    assert body == booking_payload


def test_update_booking_with_token(booker, booking_id, booking_payload, token):
    changed = {**booking_payload, "totalprice": 999, "additionalneeds": "Late checkout"}
    resp = booker.update_booking(booking_id, changed, token)
    assert resp.status_code == 200
    assert booker.get_booking(booking_id).json() == changed


def test_update_without_token_is_forbidden(booker, booking_id, booking_payload):
    resp = booker.update_booking(booking_id, {**booking_payload, "totalprice": 1}, token=None)
    assert resp.status_code == 403


def test_delete_booking(booker, booking_payload, token):
    bid = booker.create_booking(booking_payload).json()["bookingid"]
    assert booker.delete_booking(bid, token).status_code == 201
    assert booker.get_booking(bid).status_code == 404


def test_auth_rejects_bad_credentials(booker):
    resp = booker.auth("admin", "not-the-password")
    assert resp.status_code == 200  # the API reports failure in the body, not the status
    assert resp.json() == {"reason": "Bad credentials"}


def test_unknown_booking_returns_404(booker):
    assert booker.get_booking(999_999_999).status_code == 404
