# Data LMS — Learning Management System

A full-stack **Learning Management System** for data teams (Data Engineers, Data Analysts, BI Developers).
Track courses, skills, certificates, external learning, team progress, and recruitment — with a modern React UI and a Django REST API.

**Stack:** Django · React · TypeScript · PostgreSQL · Redis · Celery · Docker

---

## What this project does

| Feature | Description |
|---|---|
| **Courses** | Browse catalog, enroll, watch videos (YouTube, Vimeo, Drive, Loom), read articles |
| **Learning progress** | Mark lessons complete, track % per course; completion timestamps for audit |
| **Quizzes & assignments** | Gating quizzes must be passed before "Mark complete"; submit assignments; instructors grade |
| **Personal workspace** | Notes and to-do list per course |
| **Skills & skill gap** | Self-rate skills, see radar chart vs your job role |
| **Certificates** | PDF on course completion; public verify page with serial number |
| **External learning** | Log Coursera courses, books, and projects on a Kanban board |
| **Manager tools** | View team, assign courses, send nudges, skill heatmap |
| **Recruitment** | Create job postings, public job application form (no login required), applicant review/rating, rejection emails, suggested past applicants |
| **Gamification** | Points, badges, leaderboard, in-app notifications |
| **Admin** | User stats, audit logs, full Django Admin access |

---

## Tech stack

**Backend**
- Python · Django 5 + Django REST Framework
- PostgreSQL — main database
- Redis — caching
- Celery — background tasks (emails, async jobs)
- Mailpit — dev email inbox (for testing rejection/notification emails)
- WeasyPrint + qrcode — certificate PDF generation
- Gunicorn — app server
- Pytest — backend tests

**Frontend**
- React 18 + TypeScript
- Vite — dev/build tool
- Tailwind CSS + DaisyUI — styling
- Chart.js — analytics/skill-gap charts
- Axios — API calls
- React Router — navigation
- Framer Motion — animations

**Infra**
- Docker Compose — orchestrates 5 services: `backend`, `frontend`, `postgres`, `redis`, `mailpit`

---

## How to run the project

### Option A — Docker (recommended)

**Requirements:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

```bash
# From the project folder
copy .env.example .env          # Windows — optional, defaults work
docker compose up -d --build    # migrations + demo data seed run automatically
```

**Windows shortcut:** double-click `start-lms.bat` (if present).

First run takes **3–5 minutes** (downloading images + building). Subsequent starts take ~10 seconds with:

```bash
docker compose up -d
```

**Open in browser:**

| Service | URL |
|---|---|
| **Website (main)** | http://localhost:5173 |
| API | http://localhost:8000/api/v1/ |
| Django Admin | http://localhost:8000/admin/ |
| Email inbox (dev) | http://localhost:8025 |
| Health check | http://localhost:8000/health/ |

**Stop everything:**

```bash
docker compose down
```

---

### Option B — Local (no Docker for the app itself)

**Requirements:** Python 3.11+, Node.js 20+

```bash
# 1. Start database/services only (if you have Docker)
docker compose up -d postgres redis mailpit

# 2. Backend
cd backend
pip install -r requirements.txt

# Windows PowerShell:
$env:DATABASE_URL="postgres://lms:lms@localhost:5432/lms"
$env:SECRET_KEY="dev-secret-key-32chars-minimum!!"
$env:CORS_ALLOWED_ORIGINS="http://localhost:5173"

python manage.py migrate
python manage.py seed
python manage.py runserver 0.0.0.0:8000

# 3. Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**

---

### Re-seed demo data

```bash
cd backend
python manage.py seed
# Or with Docker:
docker compose exec backend python manage.py seed
```

---

## How to use the website

### First visit — register or log in

1. Open **http://localhost:5173**
2. **New user:** click **Register** → use a demo-account email domain (dev) → password 8+ characters with a letter and a number → optional department
3. **Existing user:** use a [demo account](#demo-login-accounts) on **Sign in**

After login you land on the **Dashboard** with shortcuts to My Learning, Skill Gap, and Courses.

**UI tips:**
- Use the **sidebar** to navigate; on mobile, tap the menu icon (☰)
- **Moon/Sun** icon toggles dark mode
- **Bell** icon shows notifications (updates every 30 seconds)
- **Avatar** menu → Profile, Certificates, Logout

---

### Learner — day-to-day use

**1. Browse and enroll**
- **Courses** → search/filter → open a course → **Enroll now**

**2. Take lessons**
- **My Learning** → pick a course → **Continue**
- Lesson list shows: ○ not started · ◔ in progress · ✓ complete
- Videos/articles: **Mark complete** (blocked until any required quiz earlier in the course is passed)
- Quizzes: **Take quiz** → submit → must pass to complete the lesson
- **Notes & tasks:** personal notes + to-do list saved per course
- **Assignments:** paste text or upload a file → **Submit**

**3. Track skills**
- **Skill Gap** — radar chart + table vs your job role
- **Profile → Skills** — rate skills 1–5

**4. External learning**
- **External** tab → **Add item** → tracked in Planned / In Progress / Completed columns

**5. Certificates**
- Complete 100% of a course → **Avatar menu → Certificates** → **Download PDF**
- Public verification: `http://localhost:5173/verify/LMS-2026-XXXXXX`

**6. Profile & leaderboard**
- **Profile** — Info, Timeline, Badges & points
- **Leaderboard** — top learners by points

---

### Instructor — grade submissions

1. Log in as `instructor1@lms.local`
2. **Instructor → Grading queue**
3. Review submissions → **Grade** → score + feedback (learner gets notified)

---

### Manager — team oversight

1. Log in as `manager1@lms.local`
2. **Manager** dashboard:
   - Team size / avg progress
   - Team table with last-completion timestamps
   - Completion audit log
   - Course progress heatmap
   - **Assign course** → select course + members
   - **Nudge** — reminder notification

---

### Recruitment module

**As Admin — create a job posting**
1. Log in as `admin@lms.local`
2. **Recruitment** (sidebar) → **Create Job** → fill title, department, description → **Create**
3. Click the job card to view applicants & suggestions

**As Public — apply for a job (no login required)**
1. Open `http://localhost:5173/apply/{job-id}`
2. Fill in name, email, phone, upload PDF resume → **Submit**

**As Manager/Admin — review applicants**
1. **Recruitment** → open a job → applicant table
2. **Review** → rate (1–5), add notes, set status
3. **Reject** → sends rejection email (check the [Mailpit inbox](http://localhost:8025))
4. **Suggested Past Applicants** — shows candidates rated ≥4 from other jobs

---

### Admin — analytics & oversight

1. Log in as `admin@lms.local`
2. **Admin** dashboard — users, active this week, completion rate, certificates
3. **Audit log** — recent system actions
4. Full user/course control via **Django Admin:** http://localhost:8000/admin/

---

## Demo login accounts

All seeded passwords follow the pattern: `{role}1234`

| Role | Email | Password | What to try |
|---|---|---|---|
| Learner | `learner1@lms.local` | `learner1234` | Courses, learn player, skill gap |
| Learner | `learner2@lms.local` … `learner15@lms.local` | `learner1234` | More team members |
| Manager | `manager1@lms.local` | `manager1234` | Team, assign, heatmap, recruitment |
| Instructor | `instructor1@lms.local` | `instructor1234` | Grading queue |
| Admin | `admin@lms.local` | `admin1234` | Admin dashboard, recruitment, Django admin |

---

## Pages & navigation

| URL path | Page | Who |
|---|---|---|
| `/login` | Sign in | Everyone |
| `/register` | Create account | New users |
| `/dashboard` | Home shortcuts | Logged in |
| `/courses` | Course catalog | All |
| `/courses/:slug` | Course detail + enroll | All |
| `/learn/:slug/:lessonId` | Lesson player | Enrolled learners |
| `/learn/.../quiz` | Quiz | Enrolled learners |
| `/learn/.../assignment` | Assignment submit | Enrolled learners |
| `/my-learning` | Enrollments | Learners |
| `/my-learning/external` | External learning board | Learners |
| `/my-learning/certifications` | Download certificates | Learners |
| `/profile` | Profile, timeline, badges | All |
| `/profile/skills` | Rate skills | All |
| `/profile/skill-gap` | Radar + gap table | All |
| `/leaderboard` | Points ranking | All |
| `/manager` | Manager dashboard | Manager, admin |
| `/instructor` | Grading queue | Instructor, admin |
| `/admin` | Analytics | Admin |
| `/recruitment` | Job postings & applicants | Manager, admin |
| `/apply/:jobId` | Public job application | **No login** |
| `/verify/:serial` | Public certificate check | **No login** |

---

## Roles & permissions

| Role | Can do |
|---|---|
| **learner** | Enroll, learn, quizzes, assignments, skills, external log, certificates |
| **instructor** | Everything learner can + grade submissions for their courses |
| **manager** | Learner features + team view, assign courses, nudges, heatmap, recruitment |
| **admin** | Full access + analytics, audit logs, recruitment, Django admin |

A user can have multiple roles (e.g. manager + learner).

---

## 5-minute demo walkthrough

1. **Login** as `learner1@lms.local` / `learner1234`
2. **Dashboard** → **Explore courses**
3. Open a course → **Enroll** → **Start learning**
4. Watch a lesson → **Mark complete**
5. **Take quiz** → pass
6. **Skill Gap** — view radar chart
7. **Profile → Timeline** — mixed activity
8. Logout → login as `manager1@lms.local` / `manager1234`
9. **Manager** → team list → **Nudge** → **Assign course**
10. Logout → login as `admin@lms.local` / `admin1234` → **Admin** stats → **Recruitment**

Optional: open `/verify/LMS-2026-...` after a completed course to see the certificate proof page.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Page blank / API errors | Ensure backend runs on port **8000** and frontend on **5173** |
| `Network Error` on login | Check `VITE_API_URL=http://localhost:8000`; CORS must allow port 5173 |
| Docker not found | Install Docker Desktop, or use [Option B — Local](#option-b--local-no-docker-for-the-app-itself) |
| `no such table` | Run `python manage.py migrate` then `python manage.py seed` |
| Lesson says "Not enrolled" | Open the course → **Enroll now**, then reopen the lesson |
| Certificate download fails | Ensure WeasyPrint is installed (Docker image includes it); complete course to 100% first |
| `Illegal option` in entrypoint script | Windows line-ending issue — convert `backend/docker-entrypoint.sh` to LF, then `docker compose restart backend` |
| Port already in use | Stop other apps using that port, or change the port mapping in `docker-compose.yml` |
| Hot reload not updating UI | Hard refresh (Ctrl+Shift+R); restart `npm run dev` |

---

## Project structure

```
LMS/
├── docker-compose.yml      # Postgres, Redis, Mailpit, backend, frontend, Celery
├── README.md                # This file
├── backend/                 # Django API
│   ├── apps/accounts/       # Users, auth, RBAC
│   ├── apps/skills/         # Skills, job roles, gap analysis
│   ├── apps/courses/        # Courses, video parser
│   ├── apps/learning/       # Enrollments, progress, quizzes
│   ├── apps/external/       # External learning tracker
│   ├── apps/certificates/   # PDF certificate generation
│   ├── apps/gamification/   # Points, badges, leaderboard
│   ├── apps/manager/        # Manager dashboard endpoints
│   ├── apps/recruitment/    # Job postings & applicants
│   ├── apps/analytics/      # Admin analytics
│   └── apps/core/           # Shared utilities
└── frontend/                 # React + Vite + Tailwind + Framer Motion
    └── src/pages/             # One page per feature
```

---

## Environment variables (backend)

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `postgres://lms:lms@localhost:5432/lms` | Database connection |
| `SECRET_KEY` | (change in prod) | JWT signing |
| `REDIS_URL` | `redis://localhost:6379/0` | Cache / Celery broker |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173` | Allowed React origin |
| `FRONTEND_URL` | `http://localhost:5173` | Certificate QR links |
| `ALLOWED_EMAIL_DOMAINS` | `sentientai.com,lms.local,test.local` | Who may register/login |
| `STORAGE_PATH` | `backend/storage` | Uploads & generated PDFs |

**API base URL:** `http://localhost:8000/api/v1/`
**Auth:** `Authorization: Bearer <access_token>` (returned on login, stored client-side).

---

## Running tests

```bash
# With Docker
docker compose exec backend python -m pytest tests/ -v

# Local
cd backend
pytest
```

---

## License & support

Internal / educational use.

For issues, check logs:

```bash
docker compose logs backend
docker compose logs frontend
```
