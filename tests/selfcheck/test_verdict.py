"""Unit tests for the verdict rules, using fake reports."""
from types import SimpleNamespace

import pytest

from verdict import classify

pytestmark = pytest.mark.selfcheck


def rep(text, when="call"):
    return SimpleNamespace(longrepr=text, when=when)


def test_wrong_value_is_app():
    assert classify(rep("AssertionError: assert 'Lee' == 'Ann'")) == "APP"


def test_missing_element_is_test():
    assert classify(rep("TimeoutError: waiting for locator(\"[data-test='x']\")")) == "TEST"


def test_network_is_env():
    assert classify(rep("requests.exceptions.ConnectionError: Max retries exceeded")) == "ENV"
    assert classify(rep("Error: net::ERR_NAME_NOT_RESOLVED at https://www.saucedemo.com/")) == "ENV"


def test_server_error_is_env():
    assert classify(rep("AssertionError: assert resp.status_code == 200 where 503")) == "ENV"


def test_setup_failure_is_test():
    assert classify(rep("KeyError: 'token'", when="setup")) == "TEST"
