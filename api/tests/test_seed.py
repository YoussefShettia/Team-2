from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..dependencies.database import Base
from ..models import model_loader  # noqa: F401  (registers every table)
from ..models.menu_items import MenuItem
from ..models.orders import Order
from ..models.reviews import Review
from ..seed import seed


def test_seed_fills_an_empty_database():
    # use a throwaway in-memory database instead of MySQL
    engine = create_engine("sqlite://")
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()

    assert seed(db) is True
    assert db.query(MenuItem).count() == 6
    assert db.query(Order).count() == 4
    assert db.query(Review).count() == 5

    # running it again does not add duplicates
    assert seed(db) is False
    assert db.query(MenuItem).count() == 6
    db.close()