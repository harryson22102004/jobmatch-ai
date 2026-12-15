from types import SimpleNamespace

from app.matching import rank_jobs
from app.schemas import CandidateProfile


def job(job_id, title, skills, remote=True, salary_max=900000, location="Remote", description=""):
    return SimpleNamespace(id=job_id, title=title, company="Example", location=location,
        description=description, required_skills=skills, salary_min=300000,
        salary_max=salary_max, remote=remote, employment_type="Internship")


def test_relevant_role_ranks_first():
    jobs = [
        job(1, "Python backend intern", ["Python", "FastAPI", "SQL"], description="Build APIs"),
        job(2, "Frontend intern", ["React", "CSS"], description="Build interfaces"),
    ]
    ranked = rank_jobs(CandidateProfile(skills=["Python", "FastAPI"], summary="backend APIs"), jobs)
    assert ranked[0].job.id == 1


def test_preference_filters():
    jobs = [
        job(1, "Remote Python Role", ["Python"]),
        job(2, "Office Python Role", ["Python"], remote=False, location="Delhi"),
        job(3, "Unpaid Python Role", ["Python"], salary_max=100000),
    ]
    profile = CandidateProfile(skills=["Python"], remote_only=True, minimum_salary=500000,
                               excluded_keywords=["unpaid"])
    assert [result.job.id for result in rank_jobs(profile, jobs)] == [1]
