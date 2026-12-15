from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.matching import rank_jobs
from app.models import Job
from app.schemas import CandidateProfile, JobCreate, JobRead, MatchResponse


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="JobMatch AI", version="0.1.0", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "jobmatch-ai"}


@app.get("/jobs", response_model=list[JobRead])
def list_jobs(limit: int = Query(default=100, ge=1, le=500), db: Session = Depends(get_db)):
    return list(db.scalars(select(Job).order_by(Job.id).limit(limit)).all())


@app.post("/jobs", response_model=JobRead, status_code=201)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    if payload.salary_min is not None and payload.salary_max is not None:
        if payload.salary_min > payload.salary_max:
            raise HTTPException(status_code=422, detail="salary_min cannot exceed salary_max")
    job = Job(**payload.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@app.post("/match", response_model=MatchResponse)
def match_jobs(profile: CandidateProfile, db: Session = Depends(get_db)):
    jobs = list(db.scalars(select(Job)).all())
    return MatchResponse(
        query_summary=f"{len(profile.skills)} skills; {profile.summary[:120]}",
        total_jobs_considered=len(jobs),
        matches=rank_jobs(profile, jobs),
    )
