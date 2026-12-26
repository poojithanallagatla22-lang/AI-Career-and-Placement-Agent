"""Role-match agent: compares the profile with the role and sample jobs (TF-IDF)."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..data_loader import JOBS, ROLES


def run(state: dict) -> dict:
    s = state["student"]
    required = ROLES[s["target_role"]]["skills"]
    have = set(s["all_skills"])
    s["fit_score"] = round(100 * len(have & set(required)) / len(required))

    profile = " ".join(s["all_skills"]) + " " + s.get("resume", "")
    texts = [profile] + [f"{j['title']} {j['description']}" for j in JOBS]
    matrix = TfidfVectorizer().fit_transform(texts)
    scores = cosine_similarity(matrix[0:1], matrix[1:])[0]
    s["job_matches"] = sorted(
        ({**job, "match": round(float(score) * 100)} for job, score in zip(JOBS, scores)),
        key=lambda j: j["match"], reverse=True)
    return {"student": s}
