🎓 AI Career & Placement Agent

An agent-style web app that helps students prepare for placements. It finds skill gaps, builds a roadmap, runs quizzes and mock interviews, and updates the plan based on results.

📖 About the project

Many students prepare for placements without knowing which skills their target job needs, where they are weak, or what to study next. Advice, practice tests and job search are usually spread across different places.

AI Career & Placement Agent brings these into one app. A student sets a target role and shares their skills or resume. The system then finds the gaps, plans the study work, checks progress through quizzes and interviews, and changes the plan based on the results.

The idea follows a simple loop: Plan → Execute → Learn → Improve.

🧩 The agents
Agent	What it does
Profile	Reads the resume and typed skills
Role match	Calculates role fit and ranks sample jobs
Skill gap	Finds missing skills and weak quiz results
Planning	Builds dated tasks and replans after quizzes
Coach	Gives advice and interview feedback

Each agent is a step in a LangGraph workflow. They use clear rules and text matching, with an optional AI model for advice and feedback.

🔄 Example journey
A student registers and chooses Python Developer with Python, Git, SQL and OOP.
The app shows a 67% skill fit, with DSA and REST API missing.
It creates a roadmap: learn the basics, build an exercise, then take a quiz.
A quiz score below 70% adds revision and retake tasks.
The student drafts a job application email or study calendar and approves it before using it.
🛡️ Responsible design
The student approves drafts; nothing is sent or scheduled automatically.
Actions such as quizzes and approvals are recorded in an activity history.
Each user can access only their own profile.
✨ Features
Register and login with salted, hashed passwords
Student profile with target career, skills and resume upload
Home dashboard with role fit, next tasks and skill progress
AI Career Guidance: compares your skills with four career paths
Resume Analyzer: rule-based score out of 100 with fixes
Skill Gap Analysis and Learning Roadmap
Quizzes and mock interviews that feed back into the plan
Job recommendations using TF-IDF text matching (sample listings)
Approvals: you approve email drafts and study calendars before using them
Progress tracking and activity history

Supported roles: Python Developer, Data Analyst, Web Developer, ML Engineer.

🛠️ Tech stack
Part	Technology
Frontend	Streamlit
Backend	FastAPI
Agent workflow	LangGraph
Matching	scikit-learn
Database	SQLite
🧠 How it works
quiz results
Profile
Role match
Skill gap
Planning
Coach
🚀 Getting started

You need Python 3.10 or newer.

bash
git clone https://github.com/YOUR-USERNAME/ai-career-agent.git
cd ai-career-agent
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt

Start the backend:

bash
uvicorn backend.main:app --port 8000

In a second terminal (activate venv again), start the frontend:

bash
streamlit run frontend/app.py

Open http://localhost:8501. API documentation is at http://localhost:8000/docs.

🤖 Optional AI feedback

The app works without an API key, using fixed rules. For AI-written coach advice and interview feedback, copy .env.example to .env and add a key for an OpenAI-compatible API. Your skill gaps and interview answers are then sent to that provider.

📁 Project structure
backend/
  agents/        profile, role match, skill gap, planning, coach
  data/          roles, quizzes, interview questions, sample jobs
  main.py        API routes
  auth.py        register and login
  workflow.py    LangGraph flow
  database.py    SQLite storage
  tools.py       email draft and calendar file
frontend/
  app.py         all screens
requirements.txt
⚠️ Limitations

This is a prototype for local use. There is no password reset, refreshing the browser logs you out, and job listings are sample data. Scores are estimates, not a hiring assessment.

🔮 Future scope

Live job APIs, React frontend, MongoDB, and automatic reminders.
