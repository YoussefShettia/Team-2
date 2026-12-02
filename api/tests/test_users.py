import pytest
from fastapi import HTTPException
from ..controllers import users as controller
from ..schemas import users as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_user_hashes_password(db_session):
    request = schema.UserCreate(email="sam@example.com", full_name="Sam Lee", password="secret123")

    created = controller.create(db_session, request)

    assert created.email == "sam@example.com"
    assert created.role == "customer"
    # the plain password is never stored
    assert created.hashed_password != "secret123"
    assert created.hashed_password == controller.hash_password("secret123")


def test_update_user_password_is_hashed(db_session):
    controller.update(db_session, item_id=1, request=schema.UserUpdate(password="newpass"))

    db_session.query.return_value.filter.return_value.update.assert_called_once_with(
        {"hashed_password": controller.hash_password("newpass")}, synchronize_session=False
    )


def test_read_user_not_found(db_session):
    db_session.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as error:
        controller.read_one(db_session, item_id=99)

    assert error.value.status_code == 404