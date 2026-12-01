import pytest
from fastapi import HTTPException
from ..controllers import recipes as controller
from ..models import recipes as model
from ..schemas import recipes as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_recipe(db_session):
    # A sandwich (id 1) uses 2 units of an ingredient (id 3)
    request = schema.RecipeCreate(sandwich_id=1, resource_id=3, amount=2)

    created = controller.create(db_session, request)

    assert created.sandwich_id == 1
    assert created.resource_id == 3
    assert created.amount == 2
    db_session.add.assert_called_once()
    db_session.commit.assert_called_once()


def test_delete_recipe_not_found(db_session):
    # Pretend the recipe does not exist
    db_session.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as error:
        controller.delete(db_session, item_id=42)

    assert error.value.status_code == 404