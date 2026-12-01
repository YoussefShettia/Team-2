import pytest
from fastapi import HTTPException
from ..controllers import resources as controller
from ..models import resources as model
from ..schemas import resources as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_resource(db_session):
    request = schema.ResourceCreate(item="Bread", amount=50)

    created = controller.create(db_session, request)

    assert created.item == "Bread"
    assert created.amount == 50
    db_session.add.assert_called_once()
    db_session.commit.assert_called_once()


def test_read_one_resource_not_found(db_session):
    # Pretend the ingredient does not exist
    db_session.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as error:
        controller.read_one(db_session, item_id=99)

    assert error.value.status_code == 404


def test_update_resource_amount(db_session):
    # Pretend the ingredient exists and has been restocked
    restocked = model.Resource(id=1, item="Bread", amount=80)
    db_session.query.return_value.filter.return_value.first.return_value = restocked

    updated = controller.update(db_session, item_id=1, request=schema.ResourceUpdate(amount=80))

    assert updated.amount == 80
    db_session.query.return_value.filter.return_value.update.assert_called_once_with(
        {"amount": 80}, synchronize_session=False
    )