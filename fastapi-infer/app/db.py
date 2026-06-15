import os
from sqlmodel import SQLModel, create_engine, Session

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./dev.db')

# sqlite needs check_same_thread flag
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith('sqlite') else {}

engine = create_engine(DATABASE_URL, echo=False, connect_args=connect_args)


def init_db():
    # import models so they are registered on SQLModel.metadata
    from . import models  # noqa: F401
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
