import re
from collections.abc import Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models import Job
from app.schemas import CandidateProfile, JobMatch, JobRead


def normalise(value: str) -> str:
    return re.sub(r"\s+", " ", value.casefold()).strip()


def job_text(job: Job) -> str:
    return " ".join([job.title, job.company, job.description, *(job.required_skills or [])])


def rank_jobs(profile: CandidateProfile, jobs: Sequence[Job]) -> list[JobMatch]:
    filtered = []
    excluded = [normalise(term) for term in profile.excluded_keywords if term.strip()]

    for job in jobs:
        searchable = normalise(f"{job.title} {job.description} {job.company}")
        if profile.remote_only and not job.remote:
            continue
        if profile.minimum_salary is not None and job.salary_max is not None:
            if job.salary_max < profile.minimum_salary:
                continue
        if any(term in searchable for term in excluded):
            continue
        filtered.append(job)

    if not filtered:
        return []

    query = " ".join([*profile.skills, profile.summary]).strip()
    try:
        matrix = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit_transform(
            [query, *(job_text(job) for job in filtered)]
        )
        lexical = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    except ValueError:
        lexical = np.zeros(len(filtered))

    candidate_skills = {normalise(skill) for skill in profile.skills if skill.strip()}
    preferred = {normalise(location) for location in profile.preferred_locations if location.strip()}
    results = []

    for job, lexical_score in zip(filtered, lexical):
        required = {normalise(skill) for skill in (job.required_skills or []) if skill.strip()}
        skills_score = len(candidate_skills & required) / len(required) if required else 0.0
        location_score = 1.0 if preferred and normalise(job.location) in preferred else 0.0
        score = 0.60 * float(lexical_score) + 0.30 * skills_score + 0.10 * location_score
        reasons = [
            f"Lexical relevance: {float(lexical_score):.2f}",
            f"Required skill overlap: {skills_score:.2f}",
        ]
        if preferred:
            reasons.append("Preferred location match" if location_score else "Outside preferred locations")
        if job.remote:
            reasons.append("Remote role")
        results.append(JobMatch(
            job=JobRead.model_validate(job),
            score=round(score, 4),
            lexical_score=round(float(lexical_score), 4),
            skills_score=round(skills_score, 4),
            location_score=round(location_score, 4),
            explanation=reasons,
        ))

    return sorted(results, key=lambda item: (-item.score, item.job.id))[:profile.top_k]
