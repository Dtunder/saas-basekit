import pytest
import src.config
from src.stripe_integration import create_checkout_session

def test_create_checkout_session_mock():
    # Ensure STRIPE_MOCK is true for this test
    original_mock = src.config.STRIPE_MOCK
    src.config.STRIPE_MOCK = True

    url = create_checkout_session("user@example.com", "premium")
    assert url.startswith("https://mock.stripe.com/checkout")
    assert "email=user@example.com" in url
    assert "plan=premium" in url

    # Restore original
    src.config.STRIPE_MOCK = original_mock

def test_create_checkout_session_mock_different_user():
    original_mock = src.config.STRIPE_MOCK
    src.config.STRIPE_MOCK = True

    url = create_checkout_session("another@example.com", "pro")
    assert url.startswith("https://mock.stripe.com/checkout")
    assert "email=another@example.com" in url
    assert "plan=pro" in url

    src.config.STRIPE_MOCK = original_mock
