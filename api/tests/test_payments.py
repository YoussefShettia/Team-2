import pytest
from fastapi import HTTPException
from decimal import Decimal
from pydantic import ValidationError
from ..controllers import payments as controller
from ..schemas import payments as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_card_payment(db_session):
    request = schema.PaymentCreate(order_id=1, amount=Decimal("15.00"), method="card")

    created = controller.create(db_session, request)

    assert created.order_id == 1
    assert created.method == "card"
    assert created.status == "pending"


def test_unknown_payment_method_is_rejected():
    with pytest.raises(ValidationError):
        schema.PaymentCreate(order_id=1, amount=Decimal("15.00"), method="bitcoin")


def test_mark_payment_completed(db_session):
    controller.update(db_session, item_id=1, request=schema.PaymentUpdate(status="completed"))

    db_session.query.return_value.filter.return_value.update.assert_called_once_with(
        {"status": "completed"}, synchronize_session=False
    )