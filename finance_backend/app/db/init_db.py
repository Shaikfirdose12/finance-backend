from app.db.session import Base, engine
from app.models import user, transaction  # import models so Base knows about them

def init_db():
    Base.metadata.create_all(bind=engine)