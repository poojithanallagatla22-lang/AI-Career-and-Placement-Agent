# 🚀 AI Career and Placement Agent

## 📌 Project Overview

The **AI Career and Placement Agent** is an intelligent application designed to help students prepare for their careers and placement opportunities. It uses Artificial Intelligence to analyze student skills, identify skill gaps, provide career guidance, recommend suitable job roles, and create personalized learning roadmaps.

The main goal of this project is to make students placement-ready by providing personalized career support in one platform.

## 🎯 Objectives

- Help students identify their strengths and weaknesses.
- Analyze resumes and extract important skills.
- Identify missing skills required for selected job roles.
- Provide personalized career guidance.
- Recommend suitable job opportunities.
- Help students prepare for interviews.
- Create personalized learning roadmaps.

## ✨ Key Features

1. **Student Registration and Login:** Allows students to create accounts and access their profiles.
2. **Resume Analyzer:** Analyzes uploaded PDF and DOCX resumes and identifies skills and important sections.
3. **Career Guidance:** Provides career suggestions based on student profiles and interests.
4. **Skill Gap Analysis:** Identifies missing skills based on the student's selected career role.
5. **Personalized Learning Roadmap:** Creates learning tasks to improve technical and professional skills.
6. **Mock Interview:** Helps students practice interview questions and receive feedback.
7. **Quiz Module:** Tests students' knowledge and evaluates their performance.
8. **Job Recommendations:** Suggests suitable sample job opportunities based on student skills.
9. **Progress Tracking:** Tracks learning activities, quiz scores, and interview practice.
10. **Approval-Based Actions:** Prepares job application email drafts and calendar files for student review and approval.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Frontend development |
| FastAPI | Backend development |
| LangGraph | AI agent workflow |
| SQLite | Database management |
| Scikit-learn | Skill and job matching |
| HTML/CSS | User interface styling |

## ⚙️ System Workflow

1. Student registers and logs into the application.
2. Student enters personal, educational, and skill details.
3. Student uploads their resume.
4. The Resume Analyzer extracts relevant information.
5. The Role Matching Agent identifies suitable career roles.
6. The Skill Gap Agent identifies missing skills.
7. The Planning Agent creates a personalized learning roadmap.
8. The Career Coach provides guidance and interview preparation.
9. Students track their progress and improve their skills.

## 📂 Project Structure

```text
AI-Career-and-Placement-Agent/
│
├── .streamlit/
├── .vscode/
├── backend/
│   ├── agents/
│   ├── data/
│   ├── auth.py
│   ├── database.py
│   ├── llm.py
│   ├── main.py
│   ├── tools.py
│   └── workflow.py
│
├── frontend/
│   └── app.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## ▶️ Installation and Execution

### Step 1: Clone the Repository

```bash
git clone https://github.com/poojithanallagatla22-lang/AI-Career-and-Placement-Agent.git
```

### Step 2: Open the Project

```bash
cd AI-Career-and-Placement-Agent
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Start the Backend

```bash
uvicorn backend.main:app --reload --port 8000
```

### Step 6: Start the Frontend

Open another terminal and run:

```bash
streamlit run frontend/app.py
```

The application will open in your browser.

## 🌟 Advantages

- Provides personalized career guidance.
- Helps students understand their skill gaps.
- Improves resume quality and interview preparation.
- Saves time in career planning.
- Supports continuous learning and skill development.
- Brings multiple placement preparation tools into one platform.

## 🔮 Future Scope

- Integration with real-time job portals.
- Advanced AI-powered resume recommendations.
- Integration with college placement systems.
- More programming languages and technical assessments.
- Advanced interview simulations.
- Cloud-based deployment.
- Improved authentication and security.

## ⚠️ Limitations

- Job recommendations currently use sample job data.
- Resume analysis depends on readable PDF or DOCX text.
- Some AI feedback requires an API key.
- The application is currently a prototype for demonstration purposes.

## 🎓 Conclusion

The **AI Career and Placement Agent** helps students prepare for their future careers through AI-based career guidance, resume analysis, skill gap identification, personalized learning plans, and interview preparation.

It provides a single platform where students can understand their abilities, improve their skills, and become more confident about placement opportunities.

**Project Name:** AI Career and Placement Agent

**Domain:** Artificial Intelligence and Career Guidance
