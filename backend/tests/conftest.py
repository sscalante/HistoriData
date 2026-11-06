import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

os.environ["HISTORIDATA_DB"] = ""


@pytest.fixture
def tmp_db(tmp_path):
    import app.config as cfg
    original = cfg.DATABASE_URL
    db_path = tmp_path / "test.db"
    cfg.DATABASE_URL = f"sqlite:///{db_path}"

    from app.db.session import engine, Base
    import app.models  # noqa
    Base.metadata.create_all(bind=engine)

    yield db_path

    Base.metadata.drop_all(bind=engine)
    cfg.DATABASE_URL = original


@pytest.fixture
def client(tmp_db):
    from app.api.server import app
    from app.api.deps import get_current_user_id

    async def _mock_user_id():
        return "test-user-00000000-0000-0000-0000-000000000000"

    app.dependency_overrides[get_current_user_id] = _mock_user_id
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
