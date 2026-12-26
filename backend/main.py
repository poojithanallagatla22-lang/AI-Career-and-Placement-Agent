"""FastAPI backend. API docs: http://localhost:8000/docs"""
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from . import auth
from . import database as db
from . import tools
from .agents import coach_agent, profile_agent
from .data_loader import INTERVIEW, JOBS, QUIZZES, ROLES
from .workflow import run_agent

app = FastAPI(title="AI Career & Placement Agent")
app.include_router(auth.router)


@app.middleware("http")
async def protect_students(request: Request, call_next):
    """Each user can open only their own student profile."""
    parts = request.url.path.strip("/").split("/")
    if parts[0] == "students":
        user = auth.current_user(request)
        if not user:
            return JSONResponse({"detail": "Please log in again"}, 401)
        if len(parts) > 1 and parts[1] != str(user[1]):
            return JSONResponse({"detail": "Not your profile"}, 403)
    return await call_next(request)


class Answers(BaseModel):
    answers: list[str]


class Interview(BaseModel):
    skill: str
    answer: str


class ActionRequest(BaseModel):
    type: str  # "email" or "calendar"
    job_id: int | None = None


class Decision(BaseModel):
    approve: bool


def find(student_id: int) -> dict:
    student = db.get_student(student_id)
    if not student:
        raise HTTPException(404, "Student not found")
    return student


def save(student: dict) -> dict:
    db.save_student(student)
    return student


@app.get("/roles")
def roles():
    return list(ROLES)


@app.post("/students")
def create(request: Request, name: str = Form(...), target_role: str = Form(...), skills: str = Form(""),
           resume: UploadFile | None = File(None)):
    if target_role not in ROLES:
        raise HTTPException(400, "Unknown role")
    text = ""
    if resume:
        try:
            text = profile_agent.resume_text(resume.filename, resume.file.read())
        except Exception:
            raise HTTPException(400, "Could not read that resume file")
    student = db.create_student({
        "name": name, "target_role": target_role, "skills": skills.split(","), "resume": text,
        "scores": {}, "tasks": [], "actions": [], "interviews": [], "log": []})
    auth.link_student(auth.current_user(request)[0], student["id"])
    student = run_agent(student)
    db.log(student, "Agent created the first roadmap")
    return save(student)


@app.get("/students/{student_id}")
def read(student_id: int):
    return find(student_id)


@app.post("/students/{student_id}/tasks/{task_id}/toggle")
def toggle(student_id: int, task_id: int):
    student = find(student_id)
    for task in student["tasks"]:
        if task["id"] == task_id:
            task["done"] = not task["done"]
            db.log(student, f"{'Completed' if task['done'] else 'Reopened'}: {task['title']}")
            return save(student)
    raise HTTPException(404, "Task not found")


@app.get("/quiz/{skill}")
def quiz(skill: str):
    if skill not in QUIZZES:
        raise HTTPException(404, "No quiz for this skill")
    return coach_agent.quiz_for(skill)


@app.post("/students/{student_id}/quiz/{skill}")
def submit_quiz(student_id: int, skill: str, body: Answers):
    student = find(student_id)
    if skill not in QUIZZES:
        raise HTTPException(404, "No quiz for this skill")
    score = coach_agent.grade(skill, body.answers)
    student["scores"][skill] = score
    student = run_agent(student)
    db.log(student, f"Quiz {skill}: {score}%. Agent replanned")
    save(student)
    return {"score": score}


@app.get("/interview")
def interview_questions():
    return {skill: item["q"] for skill, item in INTERVIEW.items()}


@app.post("/students/{student_id}/interview")
def interview(student_id: int, body: Interview):
    student = find(student_id)
    if body.skill not in INTERVIEW:
        raise HTTPException(404, "No question for this skill")
    result = coach_agent.review_answer(body.skill, body.answer)
    student["interviews"].append({"skill": body.skill, "score": result["score"]})
    db.log(student, f"Mock interview {body.skill}: {result['score']}%")
    save(student)
    return result


@app.post("/students/{student_id}/actions")
def propose(student_id: int, body: ActionRequest):
    student = find(student_id)
    if body.type == "email":
        job = next((j for j in JOBS if j["id"] == body.job_id), None)
        if not job:
            raise HTTPException(404, "Job not found")
        title, content = f"Email draft: {job['title']}", tools.email_draft(student, job)
    elif body.type == "calendar":
        pending = [t for t in student["tasks"] if not t["done"]]
        title, content = "Calendar file for pending tasks", tools.calendar_file(pending)
    else:
        raise HTTPException(400, "Unknown action")
    student["actions"].append({"id": len(student["actions"]) + 1, "type": body.type,
                               "title": title, "content": content, "status": "pending"})
    db.log(student, f"Proposed: {title}")
    return save(student)


@app.post("/students/{student_id}/actions/{action_id}")
def decide(student_id: int, action_id: int, body: Decision):
    student = find(student_id)
    for action in student["actions"]:
        if action["id"] == action_id and action["status"] == "pending":
            action["status"] = "approved" if body.approve else "rejected"
            db.log(student, f"User {action['status']}: {action['title']}")
            return save(student)
    raise HTTPException(404, "Pending action not found")


class Profile(BaseModel):
    name: str
    target_role: str
    skills: str = ""
    education: str = ""
    degree: str = ""
    location: str = ""
    interests: str = ""


@app.put("/students/{student_id}/profile")
def update_profile(student_id: int, body: Profile):
    student = find(student_id)
    if body.target_role not in ROLES:
        raise HTTPException(400, "Unknown role")
    data = body.model_dump()
    data["skills"] = data["skills"].split(",")
    student.update(data)
    student = run_agent(student)
    db.log(student, "Profile updated. Agent replanned")
    return save(student)


@app.post("/students/{student_id}/resume")
def upload_resume(student_id: int, resume: UploadFile = File(...)):
    student = find(student_id)
    try:
        text = profile_agent.resume_text(resume.filename, resume.file.read())
    except Exception:
        raise HTTPException(400, "Could not read that resume file")
    if not text.strip():
        raise HTTPException(400, "No text found. A scanned or photo resume can't be read")
    student["resume"], student["resume_name"] = text, resume.filename
    student = run_agent(student)
    db.log(student, "Resume analysed")
    return save(student)


@app.get("/role-details")
def role_details():
    return ROLES


@app.get("/students/{student_id}/resume-report")
def resume_report(student_id: int):
    student = find(student_id)
    if not student.get("resume"):
        return None
    return profile_agent.analyse(student["resume"], ROLES[student["target_role"]]["skills"])
