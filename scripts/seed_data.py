import json
from pathlib import Path

from sqlalchemy import delete

from app.database import Base, SessionLocal, engine
from app.models import Job


def main() -> None:
    Base.metadata.create_all(bind=engine)
    source = Path(__file__).resolve().parents[1] / "data" / "sample_jobs.json"
    records = json.loads(source.read_text(encoding="utf-8"))
    with SessionLocal() as db:
        db.execute(delete(Job))
        db.add_all(Job(**record) for record in records)
        db.commit()
    print(f"Seeded {len(records)} synthetic sample jobs.")


if __name__ == "__main__":
    main()
