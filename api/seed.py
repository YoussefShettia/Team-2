r"""Fill the database with sample data for the demo.

Run from the project folder:
    .venv\Scripts\python.exe -m api.seed
"""
from datetime import datetime, timedelta
from decimal import Decimal
from .controllers.users import hash_password
from .dependencies.database import SessionLocal
from .models import model_loader
from .models.menu_items import MenuItem
from .models.order_details import OrderDetail
from .models.order_items import OrderItem
from .models.orders import Order
from .models.payments import Payment
from .models.promo_codes import PromoCode
from .models.recipes import Recipe
from .models.resources import Resource
from .models.reviews import Review
from .models.sandwiches import Sandwich
from .models.users import User


def seed(db):
    """Add sample rows. Returns False if the database already has data."""
    if db.query(MenuItem).first():
        return False

    now = datetime.now()

    # --- people
    users = [
        User(email="manager@team2.com", full_name="Morgan Manager", role="manager", hashed_password=hash_password("manager123")),
        User(email="chef@team2.com", full_name="Casey Chef", role="chef", hashed_password=hash_password("chef123")),
        User(email="alex@example.com", full_name="Alex Rivera", role="customer", hashed_password=hash_password("guest")),
        User(email="jordan@example.com", full_name="Jordan Smith", role="customer", hashed_password=hash_password("guest")),
    ]
    db.add_all(users)

    # --- menu
    menu = [
        MenuItem(name="Club Sandwich", description="Turkey, bacon, lettuce, tomato", price=Decimal("9.50"), calories=650, category="classic"),
        MenuItem(name="Veggie Wrap", description="Hummus, spinach, peppers", price=Decimal("8.00"), calories=420, category="vegetarian"),
        MenuItem(name="Spicy Chicken Sandwich", description="Crispy chicken with jalapenos", price=Decimal("10.00"), calories=720, category="spicy"),
        MenuItem(name="Kids Grilled Cheese", description="Cheddar on white bread", price=Decimal("5.00"), calories=380, category="kids"),
        MenuItem(name="Garden Salad", description="Mixed greens, light vinaigrette", price=Decimal("7.00"), calories=210, category="low fat"),
        MenuItem(name="Tuna Melt", description="Tuna salad with melted swiss", price=Decimal("8.50"), calories=560, category="classic"),
    ]
    db.add_all(menu)

    # --- ingredients and recipes (sandwiches table)
    bread = Resource(item="Bread", amount=100)
    turkey = Resource(item="Turkey", amount=40)
    cheese = Resource(item="Cheese", amount=60)
    tuna = Resource(item="Tuna", amount=3)          # low on purpose to demo the ingredient warning
    lettuce = Resource(item="Lettuce", amount=50)
    db.add_all([bread, turkey, cheese, tuna, lettuce])

    club = Sandwich(sandwich_name="Club Sandwich", price=Decimal("9.50"))
    grilled = Sandwich(sandwich_name="Kids Grilled Cheese", price=Decimal("5.00"))
    melt = Sandwich(sandwich_name="Tuna Melt", price=Decimal("8.50"))
    db.add_all([club, grilled, melt])
    db.flush()

    db.add_all([
        Recipe(sandwich_id=club.id, resource_id=bread.id, amount=3),
        Recipe(sandwich_id=club.id, resource_id=turkey.id, amount=2),
        Recipe(sandwich_id=club.id, resource_id=lettuce.id, amount=1),
        Recipe(sandwich_id=grilled.id, resource_id=bread.id, amount=2),
        Recipe(sandwich_id=grilled.id, resource_id=cheese.id, amount=2),
        Recipe(sandwich_id=melt.id, resource_id=bread.id, amount=2),
        Recipe(sandwich_id=melt.id, resource_id=tuna.id, amount=2),
    ])

    # --- orders over the last few days (for date-range and revenue reports)
    alex, jordan = users[2], users[3]
    orders = [
        Order(user_id=alex.id, tracking_number="TRK1000001", order_type="delivery", status="completed",
              delivery_address="9201 University City Blvd", created_at=now - timedelta(days=2)),
        Order(user_id=jordan.id, tracking_number="TRK1000002", order_type="takeout", status="completed",
              created_at=now - timedelta(days=1)),
        Order(user_id=alex.id, tracking_number="TRK1000003", order_type="takeout", status="preparing",
              created_at=now),
        Order(user_id=jordan.id, tracking_number="TRK1000004", order_type="delivery", status="cancelled",
              delivery_address="100 Main St", created_at=now),
    ]
    db.add_all(orders)
    db.flush()

    db.add_all([
        OrderItem(order_id=orders[0].id, menu_item_id=menu[0].id, quantity=2, unit_price=menu[0].price),
        OrderItem(order_id=orders[0].id, menu_item_id=menu[3].id, quantity=1, unit_price=menu[3].price),
        OrderItem(order_id=orders[1].id, menu_item_id=menu[1].id, quantity=1, unit_price=menu[1].price),
        OrderItem(order_id=orders[1].id, menu_item_id=menu[0].id, quantity=1, unit_price=menu[0].price),
        OrderItem(order_id=orders[2].id, menu_item_id=menu[2].id, quantity=2, unit_price=menu[2].price),
        OrderItem(order_id=orders[3].id, menu_item_id=menu[5].id, quantity=1, unit_price=menu[5].price),
        OrderDetail(order_id=orders[0].id, sandwich_id=club.id, amount=2),
        OrderDetail(order_id=orders[0].id, sandwich_id=grilled.id, amount=1),
    ])

    db.add_all([
        Payment(order_id=orders[0].id, amount=Decimal("24.00"), method="card", status="completed", transaction_ref="TXN-0001"),
        Payment(order_id=orders[1].id, amount=Decimal("17.50"), method="cash", status="completed", transaction_ref="TXN-0002"),
        Payment(order_id=orders[2].id, amount=Decimal("20.00"), method="wallet", status="pending", transaction_ref="TXN-0003"),
    ])

    db.add_all([
        PromoCode(code="WELCOME5", discount_amount=Decimal("5.00"), expires_at=now + timedelta(days=30), is_active=True),
        PromoCode(code="SUMMER10", discount_amount=Decimal("10.00"), expires_at=now - timedelta(days=60), is_active=True),
    ])

    db.add_all([
        Review(menu_item_id=menu[0].id, user_id=alex.id, rating=5, comment="Best club sandwich around"),
        Review(menu_item_id=menu[0].id, user_id=jordan.id, rating=4, comment="Great, a little pricey"),
        Review(menu_item_id=menu[1].id, user_id=jordan.id, rating=4, comment="Fresh and filling"),
        Review(menu_item_id=menu[5].id, user_id=alex.id, rating=1, comment="Bread was stale and soggy"),
        Review(menu_item_id=menu[2].id, user_id=alex.id, rating=2, comment="Way too spicy for me"),
    ])

    db.commit()
    return True


if __name__ == "__main__":
    model_loader.index()
    session = SessionLocal()
    try:
        if seed(session):
            print("Sample data added.")
        else:
            print("Database already has data, nothing added.")
    finally:
        session.close()