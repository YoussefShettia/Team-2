import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from ..controllers import reviews as controller
from ..models import reviews as model
from ..schemas import reviews as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_review(db_session):
    request = schema.ReviewCreate(menu_item_id=3, user_id=1, rating=5, comment="Best club sandwich in town")

    created = controller.create(db_session, request)

    assert created.rating == 5
    assert created.comment == "Best club sandwich in town"


def test_rating_must_be_1_to_5():
    with pytest.raises(ValidationError):
        schema.ReviewCreate(menu_item_id=3, user_id=1, rating=6)


def test_reviews_for_one_dish(db_session):
    review = model.Review(id=1, menu_item_id=3, user_id=1, rating=2, comment="Too salty")
    db_session.query.return_value.filter.return_value.all.return_value = [review]

    result = controller.read_all(db_session, menu_item_id=3)

    assert result[0].comment == "Too salty"
    db_session.query.return_value.filter.assert_called_once()