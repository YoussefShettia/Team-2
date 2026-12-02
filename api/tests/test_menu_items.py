import pytest
from fastapi import HTTPException
from decimal import Decimal
from ..controllers import menu_items as controller
from ..models import menu_items as model
from ..schemas import menu_items as schema


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_menu_item(db_session):
    request = schema.MenuItemCreate(name="Veggie Wrap", price=Decimal("8.50"), calories=420, category="vegetarian")

    created = controller.create(db_session, request)

    assert created.name == "Veggie Wrap"
    assert created.category == "vegetarian"
    db_session.add.assert_called_once()


def test_filter_menu_by_category(db_session):
    wrap = model.MenuItem(id=1, name="Veggie Wrap", price=Decimal("8.50"), category="vegetarian")
    db_session.query.return_value.filter.return_value.all.return_value = [wrap]

    result = controller.read_all(db_session, category="vegetarian")

    assert [item.name for item in result] == ["Veggie Wrap"]
    db_session.query.return_value.filter.assert_called_once()


def test_full_menu_without_filter(db_session):
    controller.read_all(db_session)

    db_session.query.return_value.filter.assert_not_called()
    db_session.query.return_value.all.assert_called_once()