from datetime import date
from fastapi.testclient import TestClient
from ..controllers import orders as controller
from ..main import app
import pytest
from fastapi import HTTPException
from ..models import orders as model
from ..schemas import orders as schema
from pydantic import ValidationError

# Create a test client for the app
client = TestClient(app)


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_order(db_session):
    # Create a sample order
    order_data = {
        "user_id": 1,
        "order_type": "delivery",
        "status": "pending",
        "delivery_address": "1 Main St",
        "notes": "Test order"
    }

    order_object = model.Order(**order_data)

    # Call the create function
    created_order = controller.create(db_session, order_object)

    # Assertions
    assert created_order is not None
    assert created_order.user_id == 1
    assert created_order.order_type == "delivery"
    assert created_order.status == "pending"
    assert len(created_order.tracking_number) == 10


def test_track_order_by_tracking_number(db_session):
    # Pretend the database has an order with this tracking number
    saved_order = model.Order(id=5, user_id=1, tracking_number="ABC123XYZ0", status="preparing")
    db_session.query.return_value.filter.return_value.first.return_value = saved_order

    found_order = controller.read_by_tracking(db_session, tracking_number="ABC123XYZ0")

    assert found_order.tracking_number == "ABC123XYZ0"
    assert found_order.status == "preparing"


def test_track_order_not_found(db_session):
    # Pretend the database has no order with this tracking number
    db_session.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as error:
        controller.read_by_tracking(db_session, tracking_number="NOPE")

    assert error.value.status_code == 404


def test_read_orders_in_date_range(db_session):
    # Pretend the database returns one order for the date range
    june_order = model.Order(id=7, user_id=1, tracking_number="JUNE000001", status="completed")
    db_session.query.return_value.filter.return_value.filter.return_value.all.return_value = [june_order]

    orders = controller.read_all(db_session, start_date=date(2026, 6, 1), end_date=date(2026, 6, 30))

    assert len(orders) == 1
    assert orders[0].tracking_number == "JUNE000001"
    # one filter for the start date and one for the end date
    assert db_session.query.return_value.filter.call_count == 1
    assert db_session.query.return_value.filter.return_value.filter.call_count == 1


def test_guest_order_without_account(db_session):
    # no user_id: the customer orders as a guest with a name and phone number
    request = schema.OrderCreate(guest_name="Pat Guest", guest_phone="704-555-0199", order_type="takeout")

    created_order = controller.create(db_session, request)

    assert created_order.user_id is None
    assert created_order.guest_name == "Pat Guest"
    assert created_order.guest_phone == "704-555-0199"
    assert len(created_order.tracking_number) == 10


def test_order_needs_account_or_guest_info():
    with pytest.raises(ValidationError):
        schema.OrderCreate(order_type="takeout")


def test_delivery_order_needs_address():
    with pytest.raises(ValidationError):
        schema.OrderCreate(guest_name="Pat Guest", guest_phone="704-555-0199", order_type="delivery")