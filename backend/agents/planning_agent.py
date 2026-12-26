"""Planning agent: builds the roadmap, and replans when results change."""
from datetime import date, timedelta

from ..data_loader import RESOURCES


def run(state: dict) -> dict:
    s = state["student"]
    done = [t for t in s["tasks"] if t["done"]]
    done_titles = {t["title"] for t in done}
    pending, day = [], date.today()
    for gap in s["gaps"]:
        skill = gap["skill"]
        if gap["priority"] == "High":
            titles = [f"Revise weak areas in {skill}", f"Retake the {skill} quiz"]
        else:
            titles = [f"Learn {skill} basics", f"Build a mini exercise using {skill}",
                      f"Take the {skill} quiz"]
        for title in titles:
            if title in done_titles and gap["priority"] != "High":
                continue
            day += timedelta(days=2)
            pending.append({"title": title, "skill": skill, "due": day.isoformat(),
                            "link": RESOURCES.get(skill, ""), "done": False})
    # A revision task can repeat after a failed retake, so drop its old finished copy.
    new_titles = {t["title"] for t in pending}
    tasks = [t for t in done if t["title"] not in new_titles] + pending
    for number, task in enumerate(tasks, 1):
        task["id"] = number
    s["tasks"] = tasks
    return {"student": s}
