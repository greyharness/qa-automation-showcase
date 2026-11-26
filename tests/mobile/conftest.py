import os

import pytest

APP_PACKAGE = "com.saucelabs.mydemoapp.android"


@pytest.fixture
def driver():
    # imported here so the web/API suites don't need Appium installed
    from appium import webdriver
    from appium.options.android import UiAutomator2Options

    opts = UiAutomator2Options()
    opts.platform_name = "Android"
    opts.automation_name = "UiAutomator2"
    opts.app = os.path.abspath(os.environ.get("APP_PATH", "mda.apk"))
    opts.app_wait_activity = "*"
    opts.no_reset = False  # fresh app every test, so the cart starts empty
    opts.new_command_timeout = 120
    opts.set_capability("appium:uiautomator2ServerInstallTimeout", 120_000)
    opts.set_capability("appium:adbExecTimeout", 120_000)

    drv = webdriver.Remote(os.environ.get("APPIUM_URL", "http://127.0.0.1:4723"), options=opts)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # on failure, save what the screen looked like so CI failures can be debugged
    outcome = yield
    rep = outcome.get_result()
    drv = item.funcargs.get("driver") if hasattr(item, "funcargs") else None
    if rep.when == "call" and rep.failed and drv:
        os.makedirs("mobile-failures", exist_ok=True)
        base = os.path.join("mobile-failures", item.name)
        drv.save_screenshot(base + ".png")
        with open(base + ".xml", "w", encoding="utf8") as f:
            f.write(drv.page_source)
