import sys
from pathlib import Path

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

# Ensure backend/ root is importable for seed_services and dev_seed
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

import app.models as _models  # noqa: E402, F401
import dev_seed  # noqa: E402
import seed_services  # noqa: E402
from app.core.database import Base  # noqa: E402
from app.models.centre import AkshayaCentre  # noqa: E402
from app.models.request import ServiceRequest  # noqa: E402
from app.models.service import Service  # noqa: E402
from app.models.user import User  # noqa: E402


def test_seed_services_and_dev_seed_are_idempotent(tmp_path: Path, monkeypatch) -> None:
    db_file = tmp_path / "seed_idempotent.db"
    engine = create_engine(
        f"sqlite:///{db_file}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.setattr(seed_services, "SessionLocal", TestSession)
    monkeypatch.setattr(dev_seed, "SessionLocal", TestSession)

    seed_services.seed_services()
    dev_seed.seed_database()

    with TestSession() as s:
        counts_after_first = (
            s.scalar(select(func.count(AkshayaCentre.id))),
            s.scalar(select(func.count(Service.id))),
            s.scalar(select(func.count(User.id))),
            s.scalar(select(func.count(ServiceRequest.id))),
        )
    assert all(c > 0 for c in counts_after_first)

    # Run a second time: must not duplicate, drop, truncate, or fail
    seed_services.seed_services()
    dev_seed.seed_database()

    with TestSession() as s:
        counts_after_second = (
            s.scalar(select(func.count(AkshayaCentre.id))),
            s.scalar(select(func.count(Service.id))),
            s.scalar(select(func.count(User.id))),
            s.scalar(select(func.count(ServiceRequest.id))),
        )
    assert counts_after_second == counts_after_first
    engine.dispose()
