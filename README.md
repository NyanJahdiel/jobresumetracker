# Job Resume Tracker 

AI Powered job application tracker that uses an LLM to tailor resumes and cover letters per job opening. 
Built to solve a real problem: manually tailoring application materials for each job posting is repetitive. 
This automates the tailoring step while tracking outcomes to learn what actually works.

## Architecture

- MySQL — stores jobs, applications, tailored materials, and tailoring run history
- FastAPI  — endpoints to submit jobs, trigger tailoring, and track application status
- LLM  — generates tailored resume/cover letter content per job posting
- Cloud data platform  — syncs application data for funnel analysis and trend reporting

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running the tests

The tests use a temporary in-memory SQLite database, so MySQL does not need to be running
and your real data is never touched. From the project folder, with the virtual environment
active:

```powershell
python -m pytest
```

Add `-v` to see each test's name.
