import pytest

from src.app import activities

SIGNUP_URL = "/activities/Chess Club/signup"
EXISTING_EMAIL = "michael@mergington.edu"
NEW_EMAIL = "new.student@mergington.edu"


def test_get_activities_returns_every_activity_with_its_details(client):
    # Arrange
    expected_fields = {"description", "schedule", "max_participants", "participants"}

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert body.keys() == activities.keys()
    assert all(details.keys() == expected_fields for details in body.values())


@pytest.mark.parametrize("email", [NEW_EMAIL, "first+tag@mergington.edu"])
def test_signup_adds_participant(client, email):
    # Arrange
    before = list(activities["Chess Club"]["participants"])

    # Act
    response = client.post(SIGNUP_URL, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    participants = client.get("/activities").json()["Chess Club"]["participants"]
    assert participants == before + [email]


def test_signup_rejects_duplicate(client):
    # Arrange
    before = list(activities["Chess Club"]["participants"])

    # Act
    response = client.post(SIGNUP_URL, params={"email": EXISTING_EMAIL})

    # Assert
    assert response.status_code == 400
    assert response.json() == {"detail": "Student already signed up for this activity"}
    assert activities["Chess Club"]["participants"] == before


def test_unregister_removes_only_that_participant(client):
    # Arrange
    expected = [
        email for email in activities["Chess Club"]["participants"]
        if email != EXISTING_EMAIL
    ]

    # Act
    response = client.delete(SIGNUP_URL, params={"email": EXISTING_EMAIL})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {EXISTING_EMAIL} from Chess Club"}
    participants = client.get("/activities").json()["Chess Club"]["participants"]
    assert participants == expected


def test_unregister_rejects_student_who_never_signed_up(client):
    # Arrange
    before = list(activities["Chess Club"]["participants"])

    # Act
    response = client.delete(SIGNUP_URL, params={"email": NEW_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Student is not signed up for this activity"}
    assert activities["Chess Club"]["participants"] == before


def test_unregister_twice_returns_404(client):
    # Arrange
    client.delete(SIGNUP_URL, params={"email": EXISTING_EMAIL})

    # Act
    response = client.delete(SIGNUP_URL, params={"email": EXISTING_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Student is not signed up for this activity"}


def test_student_can_sign_up_again_after_unregistering(client):
    # Arrange
    client.delete(SIGNUP_URL, params={"email": EXISTING_EMAIL})

    # Act
    response = client.post(SIGNUP_URL, params={"email": EXISTING_EMAIL})

    # Assert
    assert response.status_code == 200
    assert EXISTING_EMAIL in activities["Chess Club"]["participants"]


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_unknown_activity_returns_404(client, method):
    # Arrange
    url = "/activities/Unknown Club/signup"

    # Act
    response = client.request(method, url, params={"email": NEW_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_missing_email_returns_422(client, method):
    # Arrange
    before = list(activities["Chess Club"]["participants"])

    # Act
    response = client.request(method, SIGNUP_URL)

    # Assert
    assert response.status_code == 422
    assert activities["Chess Club"]["participants"] == before
