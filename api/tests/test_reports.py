import pytest
from datetime import date
from decimal import Decimal
from ..controllers import reports as controller
from ..models import order_items as order_item_model
from ..models import orders as order_model


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def make_order(status, quantity, unit_price, total_amount="0.00"):
    order = order_model.Order(status=status, total_amount=Decimal(total_amount))
    order.items = [order_item_model.OrderItem(quantity=quantity, unit_price=Decimal(unit_price))]
    return order


def test_daily_revenue_skips_cancelled_orders(db_session):
    db_session.query.return_value.filter.return_value.all.return_value = [
        make_order("completed", 2, "7.50"),                       # $15.00
        make_order("completed", 1, "9.00", total_amount="4.00"),  # promo applied: $4.00
        make_order("cancelled", 5, "10.00"),                      # not counted
    ]

    report = controller.daily_revenue(db_session, day=date(2026, 12, 1))

    assert report["order_count"] == 2
    assert report["total_revenue"] == Decimal("19.00")