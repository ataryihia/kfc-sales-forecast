from collections.abc import Generator

import pytest
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, create_tables, wait_for_database
from app.demo.demo_data import seed_demo_data


@pytest.fixture(scope="session", autouse=True)
def initialized_database() -> Generator[None, None, None]:
    wait_for_database()
    create_tables()
    with SessionLocal() as db:
        seed_demo_data(db)
    yield


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    with SessionLocal() as db:
        yield db
