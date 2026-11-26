# qa-automation-showcase

[![tests](https://github.com/greyharness/qa-automation-showcase/actions/workflows/tests.yml/badge.svg)](https://github.com/greyharness/qa-automation-showcase/actions/workflows/tests.yml)

Practice repo for the stuff I do at work, on public demo sites so it can actually be shared.

- UI tests against [saucedemo.com](https://www.saucedemo.com) with Playwright
- API tests against [restful-booker](https://restful-booker.herokuapp.com/apidoc/index.html) with requests
- pytest for both, GitHub Actions runs them on every push and once a week

## Running it

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m playwright install chromium

.venv\Scripts\python -m pytest            # all of it
.venv\Scripts\python -m pytest -m smoke   # just the main flows
.venv\Scripts\python -m pytest -m ui --headed
```

## Notes

Page objects are in `pages/`, the API client is in `api/`. Locators use the site's `data-test` attributes, since that's what survives UI changes. At work we had to add test IDs to the app ourselves to get the same thing.

The API tests make their own booking and delete it after, so they don't depend on each other or on whatever data is on the shared server.

First CI run failed on the checkout test. Locally it passed every time, but on the slower GitHub runner the cart was read before the page finished navigating, so it picked up the whole product list. Fixed by waiting for the cart URL before reading. Classic "works on my machine".

Logins in `conftest.py` are the public demo ones the sites publish.

## Next
- run UI tests in Firefox and WebKit too
- visual comparison on the product page
- parallel runs
