import pytest
from datetime import date
from decimal import Decimal
from ..controllers import reports as controller
from ..models import order_items as order_item_model
from ..models import orders as order_model
from ..models import menu_items as menu_item_model
from ..models import reviews as review_model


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



def make_dish(dish_id, name, quantities, ratings):
    dish = menu_item_model.MenuItem(id=dish_id, name=name)
    dish.order_items = [order_item_model.OrderItem(quantity=q) for q in quantities]
    dish.reviews = [review_model.Review(rating=r) for r in ratings]
    return dish


def test_dish_popularity_least_popular_first(db_session):
    db_session.query.return_value.all.return_value = [
        make_dish(1, "Club Sandwich", [3, 4], [5, 4]),
        make_dish(2, "Tuna Melt", [1], [2]),
        make_dish(3, "Kids Grilled Cheese", [], []),
    ]

    report = controller.dish_popularity(db_session)

    assert [row["name"] for row in report] == ["Kids Grilled Cheese", "Tuna Melt", "Club Sandwich"]
    assert report[2]["times_ordered"] == 7
    assert report[2]["average_rating"] == 4.5
    assert report[0]["average_rating"] is None


def test_complaints_list_low_ratings(db_session):
    review = review_model.Review(menu_item_id=2, rating=1, comment="Bread was stale")
    review.menu_item = menu_item_model.MenuItem(id=2, name="Tuna Melt")
    db_session.query.return_value.filter.return_value.all.return_value = [review]

    result = controller.complaints(db_session)

    assert result == [{"menu_item_id": 2, "dish": "Tuna Melt", "rating": 1, "comment": "Bread was stale"}]