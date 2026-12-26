"""Skill-gap agent: finds missing and weak skills, ordered by priority."""
from ..data_loader import ROLES

PASS_MARK = 70


def run(state: dict) -> dict:
    s = state["student"]
    gaps = []
    for skill in ROLES[s["target_role"]]["skills"]:
        score = s["scores"].get(skill)
        if score is not None and score >= PASS_MARK:
            continue
        if score is not None:
            gaps.append({"skill": skill, "priority": "High", "reason": f"Quiz score {score}%"})
        elif skill not in s["all_skills"]:
            gaps.append({"skill": skill, "priority": "Medium", "reason": "Not found in profile"})
    s["gaps"] = sorted(gaps, key=lambda g: g["priority"] != "High")
    return {"student": s}
