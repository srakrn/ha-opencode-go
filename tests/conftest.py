import pytest


@pytest.fixture(autouse=True)
def mock_bluetooth_adapters():
    """Skip the Linux-only adapter recovery mock for this cloud integration."""
