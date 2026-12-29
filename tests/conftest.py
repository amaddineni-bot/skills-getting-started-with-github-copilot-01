from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def reset_activities():
    """Restore the in-memory database so tests don't affect each other"""
    original = deepcopy(activities)
    yield
    # Update in place because the app holds a reference to this dict
    activities.clear()
    activities.update(original)
