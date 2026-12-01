from . import (
    users,
    customers,
    orders,
    order_details,
    order_items,
    recipes,
    sandwiches,
    resources,
    menu_items,
    payments,
)

from ..dependencies.database import Base, engine


def index():
    Base.metadata.create_all(bind=engine)