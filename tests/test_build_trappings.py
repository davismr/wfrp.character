from wfrp.data.careers.data import CAREER_DATA

from wfrp.character.database import db
from wfrp.character.models.character import Character


def test_get_view_careers(client):
    for career in CAREER_DATA:
        career_title = list(CAREER_DATA[career].keys())[1]
        character = Character(
            species="Human",
            career=career,
            career_title=career_title,
            career_tier="Brass",
            status="Trappings",
        )
        db.session.add(character)
        db.session.commit()
        response = client.get(f"/create/trappings/{str(character.id)}")
        assert response.status_code == 200
        assert "<h3>Career Trappings</h3>" in response.text
