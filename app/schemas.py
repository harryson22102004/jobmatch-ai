from pydantic import BaseModel, ConfigDict, Field


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    location: str = Field(default="Not specified", max_length=200)
    description: str = ""
    required_skills: list[str] = Field(default_factory=list)
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    remote: bool = False
    employment_type: str = "Full-time"


class JobRead(JobCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CandidateProfile(BaseModel):
    skills: list[str] = Field(default_factory=list)
    summary: str = ""
    preferred_locations: list[str] = Field(default_factory=list)
    remote_only: bool = False
    minimum_salary: int | None = Field(default=None, ge=0)
    excluded_keywords: list[str] = Field(default_factory=list)
    top_k: int = Field(default=10, ge=1, le=50)


class JobMatch(BaseModel):
    job: JobRead
    score: float
    lexical_score: float
    skills_score: float
    location_score: float
    explanation: list[str]


class MatchResponse(BaseModel):
    query_summary: str
    total_jobs_considered: int
    matches: list[JobMatch]
