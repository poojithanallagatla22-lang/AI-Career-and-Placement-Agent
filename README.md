# AI Career & Placement Agent (Team Tech Titans)

Frontend: Streamlit. Backend: FastAPI. Workflow: LangGraph. Database: SQLite.

## Run in VS Code (Python 3.10 or newer)
1. Unzip, then File > Open Folder > `ai-career-agent`.
2. Open a terminal (Terminal > New Terminal):

       python -m venv venv
       venv\Scripts\activate          (Windows)
       source venv/bin/activate       (Mac/Linux)
       pip install -r requirements.txt

3. Terminal 1 (backend):

       uvicorn backend.main:app --reload --port 8000

4. Terminal 2 (frontend, activate venv again):

       streamlit run frontend/app.py

5. Open http://localhost:8501 (API docs: http://localhost:8000/docs).

If PowerShell blocks activation, use a Command Prompt terminal.

## Optional AI feedback
Copy `.env.example` to `.env` and add an API key. Without it the app uses rules.
With it, your skill gaps and interview answers are sent to that API.

## Demo flow
Register > Profile > Dashboard > Practice (take a quiz) > Roadmap (see it change) >
Jobs (draft email) > Approvals (approve and download).

## Prototype limits
- Login is basic (no password reset). Refreshing the browser logs you out. Run locally only.
- Jobs are sample data; nothing is emailed or added to a calendar automatically.
