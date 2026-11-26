# qa-automation-showcase

[![tests](https://github.com/greyharness/qa-automation-showcase/actions/workflows/tests.yml/badge.svg)](https://github.com/greyharness/qa-automation-showcase/actions/workflows/tests.yml)
[![mobile](https://github.com/greyharness/qa-automation-showcase/actions/workflows/mobile.yml/badge.svg)](https://github.com/greyharness/qa-automation-showcase/actions/workflows/mobile.yml)

Practice repo for the stuff I do at work, on public demo sites so it can actually be shared.

- UI tests against [saucedemo.com](https://www.saucedemo.com) with Playwright
- API tests against [restful-booker](https://restful-booker.herokuapp.com/apidoc/index.html) with requests
- Android tests against Sauce Labs' demo app with Appium, on an emulator in CI
- pytest for all of it, GitHub Actions runs it on every push

Latest reports: https://greyharness.github.io/qa-automation-showcase/

## Running it

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m playwright install chromium

.venv\Scripts\python -m pytest            # all of it
.venv\Scripts\python -m pytest -m smoke   # just the main flows
.venv\Scripts\python -m pytest -m ui --headed
```

Mobile needs an emulator running and Appium (`npm i -g appium`, `appium driver install uiautomator2`), then `pip install -r requirements-mobile.txt` and `pytest -m mobile` with `APP_PATH` pointing at the demo APK.

## Notes

Page objects are in `pages/`, the API client is in `api/`. Locators use the site's `data-test` attributes, since that's what survives UI changes. At work we had to add test IDs to the app ourselves to get the same thing.

The API tests make their own booking and delete it after, so they don't depend on each other or on whatever data is on the shared server.

First CI run failed on the checkout test. Locally it passed every time, but on the slower GitHub runner the cart was read before the page finished navigating, so it picked up the whole product list. Fixed by waiting for the cart URL before reading. Classic "works on my machine".

Logins in `conftest.py` are the public demo ones the sites publish.

## Bugs

Sauce Demo has logins that are broken on purpose. Every user runs the same checks and the broken ones are expected to fail. What I found is in [BUGS.md](BUGS.md). If one of those bugs gets fixed the test passes unexpectedly and CI goes red, so the list can't go stale.

## Verdicts

When something fails, the run labels it so you know where to look first:

- **APP** the site gave the wrong answer
- **TEST** the test couldn't do its job (element not found, timing)
- **ENV** the site or network was down

It's in `verdict.py`. Same idea as a tool I built at work, where half the time a "failure" turned out to be the test setup, not the app. The labels show at the end of the pytest output and in the GitHub run summary.

## Flaky check

`flaky.yml` runs the suite 5 times every night and lists any test that passed some runs and failed others. Building the bug tests turned up two of these straight away: the product list was being read before all 6 items had rendered. Fixed by waiting for the count first.

## Next
- run UI tests in Firefox and WebKit too
- visual comparison on the product page
- parallel runs
