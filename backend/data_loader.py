import json
from pathlib import Path

DATA = Path(__file__).parent / "data"


def load(name: str):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


ROLES, RESOURCES, QUIZZES = load("roles"), load("resources"), load("quizzes")
INTERVIEW, JOBS = load("interview"), load("jobs")
