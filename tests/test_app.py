import pytest


def test_root_redirects_to_frontend(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == expected_location


@pytest.mark.parametrize("filename", ["index.html", "app.js", "styles.css"])
def test_static_files_are_served_and_revalidated(client, filename):
    # Arrange
    url = f"/static/{filename}"

    # Act
    response = client.get(url)

    # Assert
    assert response.status_code == 200
    assert response.content
    assert response.headers["cache-control"] == "no-cache"


def test_activity_data_is_revalidated(client):
    # Arrange
    url = "/activities"

    # Act
    response = client.get(url)

    # Assert
    assert response.headers["cache-control"] == "no-cache"
