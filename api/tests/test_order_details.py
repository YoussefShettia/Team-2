import pytest
from fastapi import HTTPException
from ..controllers import order_details as controller
from ..models import recipes as recipe_model
from ..models import resources as resource_model
from ..schemas import order_details as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def make_recipe(item, in_stock, used_per_sandwich):
    # A recipe line: one sandwich uses `used_per_sandwich` units of an ingredient
    recipe = recipe_model.Recipe(sandwich_id=1, amount=used_per_sandwich)
    recipe.resource = resource_model.Resource(item=item, amount=in_stock)
    return recipe


def test_order_detail_uses_up_ingredients(db_session):
    bread = make_recipe("Bread", in_stock=10, used_per_sandwich=2)
    ham = make_recipe("Ham", in_stock=5, used_per_sandwich=1)
    db_session.query.return_value.filter.return_value.all.return_value = [bread, ham]

    request = schema.OrderDetailCreate(order_id=1, sandwich_id=1, amount=3)
    created = controller.create(db_session, request)

    assert created.amount == 3
    # 3 sandwiches use 6 bread and 3 ham
    assert bread.resource.amount == 4
    assert ham.resource.amount == 2
    db_session.commit.assert_called_once()


def test_order_detail_rejected_when_ingredients_run_out(db_session):
    bread = make_recipe("Bread", in_stock=3, used_per_sandwich=2)
    db_session.query.return_value.filter.return_value.all.return_value = [bread]

    request = schema.OrderDetailCreate(order_id=1, sandwich_id=1, amount=2)

    with pytest.raises(HTTPException) as error:
        controller.create(db_session, request)

    assert error.value.status_code == 400
    assert "Not enough ingredients" in error.value.detail
    assert "Bread: need 4, only 3 left" in error.value.detail
    # nothing was saved and no stock was used
    db_session.add.assert_not_called()
    assert bread.resource.amount == 3