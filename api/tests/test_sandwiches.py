import pytest
from fastapi import HTTPException
from ..controllers import sandwiches as controller
from ..models import sandwiches as model
from ..schemas import sandwiches as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_sandwich(db_session):
    request = schema.SandwichCreate(sandwich_name="BLT", price=7.25)

    created = controller.create(db_session, request)

    assert created.sandwich_name == "BLT"
    assert created.price == 7.25
    db_session.add.assert_called_once()
    db_session.commit.assert_called_once()


def test_update_sandwich_price(db_session):
    db_session.query.return_value.filter.return_value.first.return_value = model.Sandwich(
        id=1, sandwich_name="BLT", price=7.75
    )

    updated = controller.update(db_session, item_id=1, request=schema.SandwichUpdate(price=7.75))

    assert updated.price == 7.75
    db_session.query.return_value.filter.return_value.update.assert_called_once_with(
        {"price": 7.75}, synchronize_session=False
    )


def test_delete_sandwich_not_found(db_session):
    db_session.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as error:
        controller.delete(db_session, item_id=99)

    assert error.value.status_code == 404