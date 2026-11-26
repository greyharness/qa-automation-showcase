# QA Automation Showcase

[![tests](https://github.com/greyharness/qa-automation-showcase/actions/workflows/tests.yml/badge.svg)](https://github.com/greyharness/qa-automation-showcase/actions/workflows/tests.yml)

UI and API test automation in Python, run in CI on every push.

| Layer | Target | Stack |
|---|---|---|
| UI | [saucedemo.com](https://www.saucedemo.com) (practice web shop) | Playwright, pytest, page objects |
| API | [restful-booker](https://restful-booker.herokuapp.com/apidoc/index.html) (practice REST API) | requests, pytest, JSON Schema |

## What it covers
- **Login:** happy path, locked-out user, parametrised invalid input, direct URL access without a session.
- **Shopping:** sorting by price and name, cart badge on add/remove, full checkout with price check, form validation.
- **Bookings API:** create, read, update and delete; schema validation; auth token required for writes; bad credentials; unknown IDs.

## Design choices
- **Page objects** keep locators in one place; tests read as user intent.
- **Stable selectors:** elements are found by their test attribute (`data-test`), never by CSS paths or text that changes.
- **Self-cleaning fixtures:** every API test creates its own booking and deletes it afterwards, so tests don't depend on each other or on shared data.
- **Web-first assertions** (`expect(...)`) wait for the page instead of using sleeps.
- **CI matrix:** API and UI suites run as separate jobs, plus a weekly scheduled run to catch drift. Each run uploads an HTML report, and UI failures keep a Playwright trace for debugging.

## Run locally
```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt      # Windows: .venv\Scripts\pip
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pytest                     # everything
.venv/bin/python -m pytest -m smoke            # critical path only
.venv/bin/python -m pytest -m ui --headed      # watch the browser
```

## Layout
```
pages/      page objects (login, inventory, cart, checkout)
api/        REST client
tests/ui/   browser tests
tests/api/  API tests
conftest.py fixtures: logged-in session, API client, auth token, booking lifecycle
```

The credentials in `conftest.py` are the public demo logins published by the practice sites.
