# SkillBridge – AI Resume Skill Gap Analyzer

> *"Analyze Your Skills. Discover Your Potential. Build Your Future."*

A complete, modular, responsive SaaS web application built with **Flask**, **SQLAlchemy**, **Bootstrap 5**, **Chart.js**, **Scikit-learn**, **PyMuPDF**, **python-docx**, and **ReportLab** for college students, fresh graduates, and job seekers.

---

## Features Implemented

1. **Modern SaaS Landing Page** — Hero with custom SVG illustration, core capability cards, 6 feature cards, 4-step workflow, Why Choose SkillBridge section, About, Contact, Privacy Policy, and Terms.
2. **Authentication & Security** — Registration with full academic fields, Login with Remember Me, Forgot/Reset Password via signed tokens, PBKDF2 password hashing, CSRF protection, ORM SQL injection protection, strict user-only data isolation, and role-based Admin access control.
3. **Resume Upload & Review** — Drag-and-drop PDF/DOCX upload, PyMuPDF & python-docx extraction (including DOCX tables), structured section parsing (contact, education, projects, certifications, experience), and interactive skill review (add/remove before analysis).
4. **Job Description & Role Analysis** — Choose a predefined career role OR paste any custom job description with NLP skill extraction.
5. **Explainable AI Skill Matching Engine** — Weighted deterministic scoring with exact canonical/alias matches, skill-ontology relation matching, and Scikit-learn TF-IDF (word + character n-gram) cosine similarity. Optional auto-detection for **Sentence Transformers (`all-MiniLM-L6-v2`)** and **spaCy (`en_core_web_sm`)** when installed.
6. **Skill Gap Report & PDF Export** — Overall compatibility ring, Doughnut & stacked category Bar charts, missing skill priority table, full comparison breakdown, and downloadable branded **ReportLab PDF** report.
7. **Career Role Recommendations** — Evaluates resume skills against all active career roles (clearly labeled as *Recommended Career Roles*, not fake live vacancies).
8. **Personalized Learning Roadmap** — Converts skill gaps into prioritized tasks (`High`/`Medium`/`Low`), official learning resources, deadlines, and statuses (`Not Started`, `In Progress`, `Completed`).
9. **Skill Progress Tracker & Verification Quizzes** — Previous vs. current mastery bars, quiz attempt history, and interactive multiple-choice verification quizzes (70% pass threshold earns Verified status).
10. **Email Notifications & Scheduler** — Flask-Mail integration with safe local console mode (`MAIL_SUPPRESS_SEND=true`), per-event user preferences, duplicate-prevention keys, and **APScheduler** deadline reminders.
11. **Admin Dashboard** — Separate admin login, analytics charts, and CRUD management for Users, Job Roles, Required Skills, Skill Catalog, Learning Resources, and Skill Categories.

---

## How Compatibility Score Is Calculated

Every score is deterministic and transparently displayed in every report:

- **Importance Weights:** `High = 3`, `Medium = 2`, `Low = 1`
- **Match Credit:** `Exact Match = 100%`, `Partial / Related Match = 50%`, `Missing = 0%`
- **Formula:** `Compatibility Score = (Earned Weight / Total Required Weight) × 100`

---

## Quick Start (Windows PowerShell)

```powershell
cd C:\Users\prathna\.gemini\antigravity\scratch\skillbridge

# Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# Copy environment template (optional for custom SMTP/SECRET_KEY)
copy .env.example .env

# Run SkillBridge
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

### Demo Accounts (Seeded Automatically)

| Role | Email | Password |
| :--- | :--- | :--- |
| **Student** | `student@skillbridge.local` | `Student@1234` |
| **Admin** | `admin@skillbridge.local` | `Admin@1234` |

*(The demo student account includes a sample resume and a real skill-gap report calculated by the actual matching engine.)*

---

## Optional Heavy ML Upgrades

By default, SkillBridge runs fast and cleanly using **Scikit-learn TF-IDF cosine similarity + NLTK + Curated Skill Ontology**. If you want to enable transformer embeddings or spaCy NER later:

```powershell
pip install sentence-transformers spacy
python -m spacy download en_core_web_sm
```

`services/skill_matcher.py` and `services/skill_extractor.py` will automatically detect and label them in the report UI.

---

## Folder Structure

```
skillbridge/
├── app.py                  # Flask application factory & CSRF/security wiring
├── config.py               # Environment & app configuration
├── models.py               # SQLAlchemy ORM models (14+ tables)
├── seed.py                 # Idempotent database seeder
├── requirements.txt        # Python dependencies
├── routes/                 # Modular Flask blueprints
│   ├── main.py
│   ├── auth.py
│   ├── dashboard.py
│   ├── resume.py
│   ├── analysis.py
│   ├── jobs.py
│   ├── learning.py
│   └── admin.py
├── services/               # AI, NLP, extraction, PDF & email services
│   ├── skill_catalog.py
│   ├── resume_parser.py
│   ├── skill_extractor.py
│   ├── skill_matcher.py
│   ├── job_recommender.py
│   ├── report_generator.py
│   ├── email_service.py
│   └── scheduler_service.py
├── utils/
│   └── security.py         # CSRF, RBAC, email/password/file validators
├── templates/              # Bootstrap 5 Jinja2 SaaS templates
├── static/                 # Custom CSS, JS, Chart.js helpers, SVG artwork
├── uploads/                # Securely stored user resumes
├── reports/                # Generated ReportLab PDF reports
└── instance/               # SQLite database (skillbridge.db)
```
