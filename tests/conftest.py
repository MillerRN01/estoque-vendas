import os, tempfile
db_fd, db_path = tempfile.mkstemp(suffix=".db")
os.close(db_fd)
os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

import pytest
from src.database import init_db

init_db()

@pytest.fixture(scope="session", autouse=True)
def cleanup_db():
    yield
    try:
        os.remove(db_path)
    except OSError:
        pass
