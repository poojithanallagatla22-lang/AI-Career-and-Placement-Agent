"""Streamlit frontend for the AI Career & Placement Agent."""
from html import escape

import re
from datetime import datetime

import requests
import streamlit as st

API = "http://127.0.0.1:8000"  # "localhost" adds about 2 s per request on Windows


@st.cache_resource
def http():
    return requests.Session()
st.set_page_config(page_title="AI Career Agent", page_icon="🎯", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;800&display=swap');
html,body,p,h1,h2,h3,input,textarea,label {font-family:'Manrope',sans-serif}
h1,h2,h3 {font-family:'Manrope',sans-serif !important; font-weight:800 !important; color:#151B33}
[data-testid="stSidebar"] {background:#fff; border-right:1px solid #E6E8F2}
[data-testid="stSidebar"] button {justify-content:flex-start; border:0; border-radius:12px; background:transparent}
[data-testid="stSidebar"] button[kind="primary"] {background:#EEEBFF; color:#4B21B5}
[data-testid="stForm"], [data-testid="stMetric"], [data-testid="stExpander"] {background:#fff; border:1px solid #E6E8F2; border-radius:18px; padding:18px}
.card {background:#fff; border:1px solid #E6E8F2; border-radius:18px; padding:20px; margin-bottom:14px}
.big {font-size:32px; font-weight:800; color:#4B21B5}
.muted {color:#5B637F; font-size:14px}
.hero {background:#3B27B0; color:#fff; border-radius:22px; padding:30px; margin-bottom:18px}
.hero h1 {color:#fff !important; padding-top:0}
.chip {display:inline-block; background:#EEEBFF; color:#4B21B5; border-radius:20px; padding:4px 14px; margin:3px; font-weight:600}
.warn {background:#FFF1DC; color:#8A4500}
.bar {height:8px; border-radius:8px; background:#ECEEF6; margin:6px 0 12px}
.bar div {height:8px; border-radius:8px; background:#4F46E5}
[data-testid="stSidebar"] button > div {justify-content:flex-start; width:100%}
[data-testid="stSidebar"] button[kind="primary"] {background:#4F46E5; color:#fff}
[data-testid="stSidebar"] button[kind="primary"] p {color:#fff}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.3rem}
.group {font-size:12px; font-weight:800; color:#5B637F; margin:10px 0 0 10px}
.block-container {padding-top:2.5rem; max-width:1200px}
.st-key-hero {background:#3B27B0; border-radius:22px; padding:24px 30px}
.st-key-hero h1, .st-key-hero p {color:#fff !important}
.st-key-hero h1 {padding:0; font-size:34px}
.st-key-hero button {background:#fff; color:#3B27B0; border:0; border-radius:12px}
.ring {width:130px; height:130px; border-radius:50%; display:flex; align-items:center; justify-content:center; margin:auto}
.ring div {width:100px; height:100px; border-radius:50%; background:#3B27B0; color:#fff; display:flex; align-items:center; justify-content:center; font-size:26px; font-weight:800}
.grid {display:grid; gap:16px; margin-bottom:16px}
.grid .card {margin:0}
.three {grid-template-columns:repeat(3,1fr)}
.two {grid-template-columns:3fr 2fr}
@media (max-width:800px) {.three, .two {grid-template-columns:1fr}}
.row {display:flex; gap:12px; align-items:center; padding:12px 0; border-top:1px solid #ECEEF6}
.grow {flex:1}
.num {width:30px; height:30px; border-radius:50%; background:#EEEBFF; color:#4B21B5; display:flex; align-items:center; justify-content:center; font-weight:800}
.split {display:flex; justify-content:space-between; font-size:14px}
.st-key-coach {background:#fff; border:1px solid #E6E8F2; border-radius:18px; padding:18px 22px}
.logo {display:flex; gap:12px; align-items:center}
.logo span, .avatar {width:44px; height:44px; border-radius:13px; background:#4F46E5; color:#fff; display:flex; align-items:center; justify-content:center; font-weight:800}
.avatar {border-radius:50%; background:#FBBF24; color:#151B33}
.fit {background:#F3F1FF; border-radius:14px; padding:12px; font-size:13px; font-weight:800}
.fit .bar {background:#fff; margin-bottom:0}
[data-testid="stSidebar"] button {min-height:36px}
.st-key-hero button p {color:#3B27B0 !important; font-weight:800}
[data-testid="stMarkdownContainer"] {margin-bottom:0 !important}
.logo, .fit {margin:4px 0}
</style>""", unsafe_allow_html=True)


def html(content: str):
    st.markdown(content, unsafe_allow_html=True)


def title(heading: str, sub: str):
    html(f'<h1>{heading}</h1><p class="muted">{sub}</p>')


def card(label: str, value, note: str = ""):
    html(f'<div class="card"><div class="muted">{label}</div><div class="big">{value}</div><div class="muted">{note}</div></div>')


def chips(items, kind: str = ""):
    html("".join(f'<span class="chip {kind}">{escape(i.upper())}</span>' for i in items) or '<p class="muted">None</p>')


def bar(label: str, percent: int):
    html(f'<div>{escape(label)} · {percent}%</div><div class="bar"><div style="width:{percent}%"></div></div>')


def api(method: str, path: str, **kwargs):
    if "token" in st.session_state:
        kwargs["headers"] = {"Authorization": f"Bearer {st.session_state.token}"}
    try:
        response = http().request(method, API + path, timeout=90, **kwargs)
    except requests.ConnectionError:
        st.error("Backend is not running. Start it first (see README).")
        st.stop()
    if response.status_code == 401 and "token" in st.session_state:
        st.session_state.clear()
        st.rerun()
    if not response.ok:
        st.error(response.json().get("detail", "Request failed") if response.headers.get(
            "content-type", "").startswith("application/json") else "Server error")
        st.stop()
    return response.json()


def auth_page():
    left, right = st.columns([6, 5], gap="large")
    steps = [("Plan", "A roadmap for your target role"), ("Execute", "Daily tasks and applications"),
             ("Learn", "Quizzes and mock interviews"), ("Improve", "The plan changes with your results")]
    left.markdown('<div class="hero"><h1>AI Career & Placement Agent</h1>'
                  '<p>Become placement-ready, one step at a time.</p>'
                  + "".join(f'<div class="step"><b>{a}</b><br>{b}</div>' for a, b in steps)
                  + "</div>", unsafe_allow_html=True)
    with right:
        for tab, label, path in zip(st.tabs(["Log in", "Register"]),
                                    ["Log in", "Create account"], ["login", "register"]):
            with tab, st.form(path):
                email = st.text_input("Email", key=f"{path}-email")
                password = st.text_input("Password", type="password", key=f"{path}-password",
                                         help="At least 8 characters")
                again = (st.text_input("Confirm password", type="password")
                         if path == "register" else password)
                if st.form_submit_button(label, type="primary", width="stretch"):
                    if password != again:
                        st.error("The passwords don't match.")
                    else:
                        session = api("POST", f"/auth/{path}",
                                      json={"email": email, "password": password})
                        st.session_state.token = session["token"]
                        if session["student_id"]:
                            st.session_state.student_id = session["student_id"]
                        st.rerun()


def profile_page(s=None):
    title("Tell us about yourself", "A complete profile helps every agent give you relevant guidance.")
    s = s or {}
    roles = api("GET", "/roles")
    levels = ["Diploma", "Undergraduate", "Postgraduate"]
    with st.form("profile"):
        a, b = st.columns(2)
        name = a.text_input("Full name", s.get("name", ""))
        education = b.selectbox("Education level", levels, index=levels.index(s["education"]) if s.get("education") in levels else 1)
        degree = a.text_input("Degree / major", s.get("degree", ""), placeholder="e.g. B.Tech Computer Science")
        location = b.text_input("Preferred location", s.get("location", ""), placeholder="e.g. Bengaluru")
        role = a.selectbox("Target career", roles, index=roles.index(s["target_role"]) if s else 0)
        interests = b.text_input("Interests", s.get("interests", ""), placeholder="AI, web development")
        skills = st.text_input("Current skills (comma separated)", ", ".join(x.strip() for x in s.get("skills", []) if x.strip()), placeholder="python, sql, communication")
        resume = None if s else st.file_uploader("Resume (optional)", type=["pdf", "docx", "txt"])
        if st.form_submit_button("Save profile", type="primary"):
            if not name.strip():
                st.warning("Please enter your name.")
                return
            data = {"name": name, "target_role": role, "skills": skills, "education": education,
                    "degree": degree, "location": location, "interests": interests}
            if s:
                student_id = s["id"]
            else:
                files = {"resume": (resume.name, resume.getvalue())} if resume else None
                student_id = api("POST", "/students", files=files, data={"name": name, "target_role": role, "skills": skills})["id"]
                st.session_state.student_id = student_id
            api("PUT", f"/students/{student_id}/profile", json=data)
            st.rerun()


def go(name: str):
    st.session_state.page = name


def dashboard(s):
    done, total = sum(t["done"] for t in s["tasks"]), len(s["tasks"])
    fit, gaps = s["fit_score"], [g["skill"].upper() for g in s["gaps"]]
    required = api("GET", "/role-details")[s["target_role"]]["skills"]
    pending = [t for t in s["tasks"] if not t["done"]]
    with st.container(key="hero"):
        left, right = st.columns([4, 1], vertical_alignment="center")
        with left:
            html(f'<h1>Welcome, {escape(s["name"])}</h1><p>Your goal: {s["target_role"]}. Skills to go: {len(gaps)}.</p>')
            st.button("Continue learning", key="continue", on_click=go, args=("Learning Roadmap",))
        right.markdown(f'<div class="ring" style="background:conic-gradient(#FBBF24 {fit}%,#6D5BD0 0)"><div>{fit}%</div></div>', unsafe_allow_html=True)
    stats = [("Role skill fit", f"{fit}%", "#4B21B5", f"{sum(x in s['all_skills'] for x in required)} of {len(required)} skills found"),
             ("Tasks done", f"{done} / {total}", "#1D4ED8", escape(pending[0]["title"]) if pending else "All done"),
             ("Skill gaps", len(gaps), "#9A4D00", ", ".join(gaps) or "None")]
    html('<div class="grid three">' + "".join(
        f'<div class="card"><div class="muted">{a}</div><div class="big" style="color:{c}">{b}</div><div class="muted">{d}</div></div>'
        for a, b, c, d in stats) + "</div>")
    tasks = "".join(f'<div class="row"><span class="num">{i}</span><span class="grow">{escape(t["title"])}</span><span class="muted">{t["due"]}</span></div>'
                    for i, t in enumerate(pending[:4], 1)) or '<p class="muted">No pending tasks.</p>'
    skills = ""
    for skill in required:
        ok = skill not in [g["skill"] for g in s["gaps"]]
        skills += (f'<div class="split"><span>{skill.upper()}</span><span>{"Found" if ok else "To learn"}</span></div>'
                   f'<div class="bar"><div style="width:{100 if ok else 8}%;background:{"#4F46E5" if ok else "#D97706"}"></div></div>')
    html(f'<div class="grid two"><div class="card"><h4>Next on your roadmap</h4>{tasks}</div><div class="card"><h4>Your skills</h4>{skills}</div></div>')
    with st.container(key="coach"):
        left, right = st.columns([4, 1], vertical_alignment="center")
        left.markdown(f'<b>Coach advice</b><div class="muted">{escape(s["advice"])}</div>', unsafe_allow_html=True)
        right.button("Start mock interview", key="interview", on_click=go, args=("Mock Interview",))


def guidance(s):
    title("AI Career Guidance", "How your current skills match each career path.")
    fits = []
    for role, info in api("GET", "/role-details").items():
        have = [x for x in info["skills"] if x in s["all_skills"]]
        fits.append((round(100 * len(have) / len(info["skills"])), role, info, have))
    for percent, role, info, have in sorted(fits, reverse=True, key=lambda f: f[0]):
        with st.container(border=True):
            bar(role, percent)
            st.write(info["description"])
            chips([x for x in info["skills"] if x not in have], "warn")


def resume_page(s):
    title("Resume Analyzer", f"Upload your resume to score it for the {s['target_role']} role.")
    file = st.file_uploader("Resume (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"])
    # Analyse each newly chosen file straight away
    if file and st.session_state.get("analysed") != file.file_id:
        api("POST", f"/students/{s['id']}/resume", files={"resume": (file.name, file.getvalue())})
        st.session_state.analysed = file.file_id
        st.rerun()
    report = api("GET", f"/students/{s['id']}/resume-report")
    if not report:
        st.info("No resume analysed yet.")
        return
    score = report["score"]
    verdict = "Strong" if score >= 80 else "Good start, needs work" if score >= 50 else "Needs major changes"
    card(f"Score for {escape(s.get('resume_name', 'your last resume'))}", f"{score} / 100",
         f"{verdict}. 40 points are role skills, 60 are resume content. A rule-based estimate.")
    left, right = st.columns(2)
    with left:
        st.subheader("Fix these")
        fixes = [c["fix"] for c in report["checks"] if not c["ok"]]
        fixes += [f"Learn and add the skill: {x.upper()}" for x in report["missing"]]
        for fix in fixes or ["Nothing major to fix"]:
            st.write("⚠️ " + fix)
    with right:
        st.subheader("Already good")
        for c in report["checks"]:
            if c["ok"]:
                st.write("✅ " + c["label"])
        chips(report["found"])


def gaps_page(s):
    title("Skill Gap Analysis", f"What {s['target_role']} needs, compared with your profile and quiz scores.")
    for skill in api("GET", "/role-details")[s["target_role"]]["skills"]:
        score = s["scores"].get(skill)
        percent = score if score is not None else (100 if skill in s["all_skills"] else 0)
        note = "quiz score" if score is not None else "listed in profile" if percent else "not found"
        bar(f"{skill.upper()} ({note})", percent)


def roadmap(s):
    title("Learning Roadmap", "Your plan, in order.")
    if not s["tasks"]:
        st.success("No tasks right now.")
    for t in s["tasks"]:
        with st.container(border=True):
            left, right = st.columns([5, 1])
            left.markdown(f"{'✅' if t['done'] else '⬜'} **{t['title']}**  \nDue {t['due']} · [Open resource]({t['link']})")
            if right.button("Undo" if t["done"] else "Done", key=f"task{t['id']}"):
                api("POST", f"/students/{s['id']}/tasks/{t['id']}/toggle")
                st.rerun()


def progress(s):
    title("Progress Tracking", "Your tasks, quizzes and interviews.")
    done, total = sum(t["done"] for t in s["tasks"]), len(s["tasks"])
    bar("Roadmap completed", round(100 * done / total) if total else 0)
    for heading, scores in [("Quiz scores", s["scores"]), ("Latest interview scores", {i["skill"]: i["score"] for i in s["interviews"]})]:
        st.subheader(heading)
        if not scores:
            st.caption("Nothing yet.")
        for skill, score in scores.items():
            bar(skill.upper(), score)


def practice(s):
    title("Mock Interview", "Practise questions and take quizzes. Your roadmap adapts to the results.")
    questions = api("GET", "/interview")
    skill = st.selectbox("Skill", list(questions))
    quiz_tab, interview_tab = st.tabs(["Quiz", "Mock interview"])
    with quiz_tab:
        with st.form(f"quiz-{skill}"):
            answers = [st.radio(q["q"], q["options"], index=None, key=f"{skill}{i}")
                       for i, q in enumerate(api("GET", f"/quiz/{skill}"))]
            if st.form_submit_button("Submit quiz"):
                if None in answers:
                    st.warning("Answer all questions.")
                else:
                    result = api("POST", f"/students/{s['id']}/quiz/{skill}",
                                 json={"answers": answers})
                    st.success(f"Score: {result['score']}%. Your roadmap has been updated.")
    with interview_tab:
        st.write(questions[skill])
        answer = st.text_area("Your answer", key=f"answer-{skill}")
        if st.button("Get feedback") and answer.strip():
            result = api("POST", f"/students/{s['id']}/interview",
                         json={"skill": skill, "answer": answer})
            st.metric("Score", f"{result['score']}%")
            st.write(result["feedback"])


def jobs(s):
    title("Job Recommendations", "Sample listings for demonstration, not real vacancies.")
    for i, job in enumerate(s["job_matches"]):
        with st.container(border=True):
            bar(f"{job['title']} · {job['company']} · text match", job["match"])
            st.write(job["description"])
            if st.button("Draft application email", key=f"job{job['id']}"):
                api("POST", f"/students/{s['id']}/actions", json={"type": "email", "job_id": job["id"]})
                st.success("Draft created. Review it under Approvals.")


def decide(student_id: int, action_id: int, approve: bool):
    api("POST", f"/students/{student_id}/actions/{action_id}", json={"approve": approve})


def approval_card(s, a):
    calendar = a["type"] == "calendar"
    with st.container(border=True):
        heading = "📅 Add your study plan to your calendar?" if calendar else "✉️ Use this job application email?"
        st.subheader(heading)
        if calendar:
            dates = re.findall(r"DTSTART;VALUE=DATE:(\d{8})", a["content"])
            names = re.findall(r"SUMMARY:(.*?)\r?\n", a["content"])
            st.dataframe([{"Date": datetime.strptime(d, "%Y%m%d").strftime("%d %b %Y"), "Task": n}
                          for d, n in zip(dates, names)], hide_index=True, width="stretch")
        else:
            st.caption(a["title"].replace("Email draft: ", "For the job: "))
            st.text(a["content"])
        if a["status"] == "pending":
            yes, no, _ = st.columns([1, 1, 3])
            yes.button("✅ Yes, approve", key=f"yes{a['id']}", type="primary", on_click=decide, args=(s["id"], a["id"], True))
            no.button("✖ No, reject", key=f"no{a['id']}", on_click=decide, args=(s["id"], a["id"], False))
        elif a["status"] == "approved":
            st.success("Approved. Download your study plan below." if calendar
                       else "Approved. Download it, then copy it into your email. Nothing is sent for you.")
            if calendar:
                rows = "".join(f"<tr><td>{datetime.strptime(d, '%Y%m%d'):%d %b %Y}</td><td>{escape(n)}</td></tr>"
                               for d, n in zip(dates, names))
                page = ('<!doctype html><meta charset="utf-8"><title>My study plan</title>'
                        "<style>body{font-family:sans-serif;margin:32px}td,th{border:1px solid #ccc;padding:10px 16px;text-align:left}"
                        f"table{{border-collapse:collapse}}</style><h1>My study plan</h1><table><tr><th>Date</th><th>Task</th></tr>{rows}</table>")
                st.download_button("⬇ Download study plan (to read)", page, "study-plan.html", "text/html",
                                   key=f"read{a['id']}", type="primary")
                st.download_button("⬇ Download calendar file (for Google Calendar)", a["content"], "study-plan.ics",
                                   "text/calendar", key=f"dl{a['id']}")
            else:
                st.download_button("⬇ Download email", a["content"], "email.txt", "text/plain", key=f"dl{a['id']}")
        else:
            st.info("You rejected this. Nothing was used.")


def approvals(s):
    title("Approvals", "The agent prepares things for you. You decide what to use.")
    for column, (step, text) in zip(st.columns(3), [("Step 1", "Agent prepares it"), ("Step 2", "You approve or reject"), ("Step 3", "You download it")]):
        with column:
            html(f'<div class="card"><div class="muted">{step}</div><b>{text}</b></div>')
    if st.button("📅 Make a calendar from my pending tasks"):
        api("POST", f"/students/{s['id']}/actions", json={"type": "calendar"})
        st.rerun()
    waiting = [a for a in reversed(s["actions"]) if a["status"] == "pending"]
    decided = [a for a in reversed(s["actions"]) if a["status"] != "pending"]
    st.subheader(f"Waiting for you ({len(waiting)})")
    if not waiting:
        st.caption("Nothing to review.")
    for a in waiting:
        approval_card(s, a)
    if decided:
        st.subheader("Already decided")
        for a in decided:
            approval_card(s, a)
    with st.expander("Activity history"):
        st.dataframe(list(reversed(s["log"])), hide_index=True, width="stretch")


if "token" not in st.session_state:
    auth_page()
    st.stop()

PAGES = {"Home Dashboard": (dashboard, "home"), "Student Profile": (profile_page, "account_circle"),
         "AI Career Guidance": (guidance, "lightbulb"), "Resume Analyzer": (resume_page, "description"),
         "Skill Gap Analysis": (gaps_page, "target"), "Learning Roadmap": (roadmap, "school"),
         "Mock Interview": (practice, "chat"), "Job Recommendations": (jobs, "work"),
         "Progress Tracking": (progress, "trending_up"), "Approvals": (approvals, "task_alt")}
page = st.session_state.setdefault("page", "Home Dashboard")
me = api("GET", f"/students/{st.session_state.student_id}") if "student_id" in st.session_state else None
GROUPS = {"Overview": ["Home Dashboard", "Student Profile", "Progress Tracking"],
          "Build your skills": ["Skill Gap Analysis", "Learning Roadmap", "Mock Interview"],
          "Get placed": ["AI Career Guidance", "Resume Analyzer", "Job Recommendations", "Approvals"]}
counts = {}
if me:
    counts = {"Skill Gap Analysis": len(me["gaps"]),
              "Learning Roadmap": sum(not t["done"] for t in me["tasks"])}
with st.sidebar:
    html('<div class="logo"><span>CA</span><div><b>Career Agent</b><div class="muted">Team Tech Titans</div></div></div>')
    for group, names in GROUPS.items():
        html(f'<div class="group">{group}</div>')
        for name in names:
            label = f"{name} :orange-badge[{counts[name]}]" if counts.get(name) else name
            # on_click switches page in one pass, without a second rerun
            st.button(label, key=f"nav-{name}", icon=":material/fiber_manual_record:", on_click=go, args=(name,),
                      width="stretch", type="primary" if name == page else "secondary")
    if me:
        fit = me["fit_score"]
        initials = "".join(w[0] for w in me["name"].split()[:2]).upper()
        html(f'<div class="fit"><div class="split"><span>Role skill fit</span><span>{fit}%</span></div><div class="bar"><div style="width:{fit}%"></div></div></div>')
        html(f'<div class="logo"><div class="avatar">{escape(initials)}</div><div><b>{escape(me["name"])}</b><div class="muted">{me["target_role"]}</div></div></div>')
    if st.button("Log out", icon=":material/logout:"):
        st.session_state.clear()
        st.rerun()

if "student_id" in st.session_state:
    PAGES[page][0](me)
else:
    profile_page()
