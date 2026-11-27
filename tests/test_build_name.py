from wfrp.character.database import db
from wfrp.character.models.character import Character


def test_get_view(client):
    character = Character()
    db.session.add(character)
    db.session.commit()
    response = client.get(f"/create/name/{str(character.id)}")
    assert response.status_code == 200
    assert "<h1>Character Name</h1>" in response.text


def test_post_view(client):
    character = Character()
    db.session.add(character)
    db.session.commit()
    response = client.post(
        f"/create/name/{str(character.id)}",
        data={
            "name": "Frodo Baggins",
        },
    )
    assert response.status_code == 302
    assert response.location == f"/character/{str(character.id)}"


def test_post_view_invalid(client):
    character = Character()
    db.session.add(character)
    db.session.commit()
    response = client.post(
        f"/create/name/{str(character.id)}",
        data={
            "name": "",
        },
    )
    assert response.status_code == 200
    assert "<h1>Character Name</h1>" in response.text
