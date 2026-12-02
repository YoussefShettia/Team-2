import pytest
from fastapi import HTTPException
from datetime import datetime
from decimal import Decimal
from ..controllers import promo_codes as controller
from ..schemas import promo_codes as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_promo_code_with_expiration(db_session):
    request = schema.PromoCodeCreate(
        code="WELCOME5", discount_amount=Decimal("5.00"), expires_at=datetime(2026, 12, 31, 23, 59)
    )

    created = controller.create(db_session, request)

    assert created.code == "WELCOME5"
    assert created.discount_amount == Decimal("5.00")
    assert created.expires_at == datetime(2026, 12, 31, 23, 59)


def test_deactivate_promo_code(db_session):
    controller.update(db_session, item_id=1, request=schema.PromoCodeUpdate(is_active=False))

    db_session.query.return_value.filter.return_value.update.assert_called_once_with(
        {"is_active": False}, synchronize_session=False
    )