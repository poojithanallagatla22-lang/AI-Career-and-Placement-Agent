"""Coach agent: quizzes, mock interview feedback and a short advice note."""
import re

from ..data_loader import INTERVIEW, QUIZZES
from ..llm import ask_llm


def quiz_for(skill: str):
    return [{"q": x["q"], "options": x["options"]} for x in QUIZZES[skill]]


def grade(skill: str, answers: list) -> int:
    questions = QUIZZES[skill]
    correct = sum(a == x["answer"] for a, x in zip(answers, questions))
    return round(100 * correct / len(questions))


def review_answer(skill: str, answer: str) -> dict:
    item = INTERVIEW[skill]
    words = answer.lower()
    hits = [k for k in item["keywords"] if re.search(rf"\b{k}", words)]
    score = round(70 * len(hits) / len(item["keywords"]) + min(len(words.split()), 30))
    feedback = ask_llm(
        f"Interview question: {item['q']}\nStudent answer: {answer}\n"
        "Give short, kind feedback: one strength and two improvements.")
    if not feedback:
        missing = [k for k in item["keywords"] if k not in hits]
        feedback = ("Good coverage of the key points." if not missing
                    else "Try to mention: " + ", ".join(missing) + ". Add a real example.")
    return {"score": score, "feedback": feedback}


def run(state: dict) -> dict:
    s = state["student"]
    names = ", ".join(g["skill"] for g in s["gaps"]) or "none"
    advice = ask_llm(f"A student is preparing for {s['target_role']}. Skill gaps: {names}. "
                     "Give 3 short, practical tips.")
    s["advice"] = advice or (f"Focus first on: {names}. Practise daily and retake quizzes."
                             if s["gaps"] else "No open gaps. Practise mock interviews and apply.")
    return {"student": s}
