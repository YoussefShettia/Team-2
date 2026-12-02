import pytest
from fastapi import HTTPException
from datetime import datetime, timedelta
from decimal import Decimal
from ..controllers import promo_codes as controller
from ..models import order_items as order_item_model
from ..models import orders as order_model
from ..models import promo_codes as model
from ..schemas import promo_codes as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def make_order():
    # an order with 2 x $7.50 = $15.00 of food
    order = order_model.Order(id=1, user_id=1, tracking_number="ABCDE12345", total_amount=Decimal("0.00"))
    order.items = [order_item_model.OrderItem(menu_item_id=1, quantity=2, unit_price=Decimal("7.50"))]
    return order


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


def test_apply_promo_code_discounts_order(db_session):
    promo = model.PromoCode(code="WELCOME5", discount_amount=Decimal("5.00"), is_active=True,
                            expires_at=datetime.now() + timedelta(days=7))
    order = make_order()
    # first query finds the promo code, second finds the order
    db_session.query.return_value.filter.return_value.first.side_effect = [promo, order]

    result = controller.apply_to_order(db_session, code="WELCOME5", order_id=1)

    assert result.total_amount == Decimal("10.00")
    db_session.commit.assert_called_once()


def test_expired_promo_code_is_rejected(db_session):
    promo = model.PromoCode(code="OLD", discount_amount=Decimal("5.00"), is_active=True,
                            expires_at=datetime.now() - timedelta(days=1))
    db_session.query.return_value.filter.return_value.first.side_effect = [promo]

    with pytest.raises(HTTPException) as error:
        controller.apply_to_order(db_session, code="OLD", order_id=1)

    assert error.value.status_code == 400
    assert error.value.detail == "Promo code has expired"
    db_session.commit.assert_not_called()