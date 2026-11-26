import requests


class BookerClient:
    """Thin client for the public restful-booker practice API."""

    def __init__(self, base_url: str = "https://restful-booker.herokuapp.com", timeout: int = 15):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json", "Content-Type": "application/json"})

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"

    def auth(self, username: str, password: str) -> requests.Response:
        return self.session.post(self._url("/auth"), json={"username": username, "password": password}, timeout=self.timeout)

    def create_booking(self, booking: dict) -> requests.Response:
        return self.session.post(self._url("/booking"), json=booking, timeout=self.timeout)

    def get_booking(self, booking_id: int) -> requests.Response:
        return self.session.get(self._url(f"/booking/{booking_id}"), timeout=self.timeout)

    def update_booking(self, booking_id: int, booking: dict, token: str | None) -> requests.Response:
        headers = {"Cookie": f"token={token}"} if token else {}
        return self.session.put(self._url(f"/booking/{booking_id}"), json=booking, headers=headers, timeout=self.timeout)

    def delete_booking(self, booking_id: int, token: str | None) -> requests.Response:
        headers = {"Cookie": f"token={token}"} if token else {}
        return self.session.delete(self._url(f"/booking/{booking_id}"), headers=headers, timeout=self.timeout)
