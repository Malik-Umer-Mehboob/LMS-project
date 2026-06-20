# Data LMS — Learning Management System

A full-stack LMS for data teams (Data Engineers, Data Analysts, BI Developers). Track courses, skills, certificates, external learning, and team progress — with a modern React UI and Django API.

**Stack:** Django · React · PostgreSQL · Redis · Docker

---

## Table of contents

1. [What this website does](#what-this-website-does)
2. [How to run the project](#how-to-run-the-project)
3. [How to use the website](#how-to-use-the-website)
4. [Demo login accounts](#demo-login-accounts)
5. [Pages & navigation](#pages--navigation)
6. [Roles & permissions](#roles--permissions)
7. [5-minute demo walkthrough](#5-minute-demo-walkthrough)
8. [Troubleshooting](#troubleshooting)
9. [For developers](#for-developers)

---

## What this website does

| Feature | Description |
|---------|-------------|
| **Courses** | Browse catalog, enroll, watch videos (YouTube, Vimeo, Drive, Loom), read articles |
| **Learning progress** | Mark lessons complete, track % per course; completion timestamps for audit |
| **Quizzes & assignments** | Gating quizzes must be passed before “Mark complete”; submit assignments; instructors grade |
| **Personal workspace** | Notes and to-do list per course (learn player + course detail) |
| **SentientAI access** | Login/register restricted to `@sentientai.com` (configurable via env) |
| **Skills & skill gap** | Self-rate skills, see radar chart vs your job role |
| **Certificates** | PDF on course completion; public verify page with serial number |
| **External learning** | Log Coursera, books, projects on a Kanban board |
| **Manager tools** | View team, assign courses, send nudges, skill heatmap |
| **Gamification** | Points, badges, leaderboard, in-app notifications |
| **Admin** | User stats, audit logs |

---

## Share with a friend (Docker ZIP)

Send the project so they only need **Docker Desktop**:

1. Run `.\scripts\package-for-friend.ps1` → creates **`LMS-share.zip`** on your Desktop  
2. Send the ZIP + tell them to read **`SHARE_WITH_FRIEND.md`** inside  
3. Friend double-clicks **`start-lms.bat`** (Windows) or runs `docker compose up -d --build`

Full sharing guide: **[SHARE_WITH_FRIEND.md](SHARE_WITH_FRIEND.md)**

---

## How to run the project

### Option A — Docker (recommended)

**Requirements:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

```bash
# From the project folder (d:\LMS or ./LMS)
copy .env.example .env          # Windows — optional, defaults work
docker compose up -d --build    # migrate + seed run automatically
```

**Windows shortcut:** double-click `start-lms.bat`

**Open in browser:**

| Service | URL |
|---------|-----|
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

### Option B — Local (no Docker for app)

**Requirements:** Python 3.11+, Node.js 20+

```bash
# 1. Start database only (if you have Docker)
docker compose up -d postgres redis mailpit

# 2. Backend
cd backend
pip install -r requirements.txt

# Windows PowerShell:
$env:DATABASE_URL="postgres://lms:lms@localhost:5432/lms"
# Or SQLite for quick test:
# $env:DATABASE_URL="sqlite:///d:/LMS/backend/db.sqlite3"

$env:SECRET_KEY="dev-secret-key-32chars-minimum!!"
$env:CORS_ALLOWED_ORIGINS="http://localhost:5173"
python manage.py migrate
python manage.py seed
# After pulling latest code (notes/todos models):
# python manage.py migrate learning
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

### First visit — Register or log in

1. Open **http://localhost:5173**
2. **New user:** click **Register** → use a **@sentientai.com** email (production) or a [demo account](#demo-login-accounts) domain in dev → password 8+ chars with letter + number → optional department
3. **Existing user:** use a [demo account](#demo-login-accounts) on **Sign in**

> **Access control:** Only allowed email domains can register, log in, and use the API. Set `ALLOWED_EMAIL_DOMAINS` in `.env` (see [For developers](#for-developers)).

After login you land on the **Dashboard** with shortcuts to My Learning, Skill Gap, and Courses.

**UI tips:**

- Use the **sidebar** (left) to navigate; on mobile, tap the menu icon (☰)
- **Moon/Sun** icon toggles dark mode
- **Bell** icon shows notifications (updates every 30 seconds)
- **Avatar** menu → Profile, Certificates, Logout

---

### Learner — day-to-day use

#### 1. Browse and enroll in a course

1. Go to **Courses** in the sidebar
2. Use the **search bar** to filter courses
3. Click a course card → read summary and curriculum
4. Click **Enroll now** (or **Start learning** if already enrolled)

**Demo courses:**

- SQL Mastery for Data Analysts  
- Building Data Pipelines with Airflow  
- Dimensional Modeling & Data Warehousing  

#### 2. Take lessons

1. **My Learning** → pick a course → **Continue** (completed courses show **date/time completed**), or open a lesson from the course page
2. Lesson player shows:
   - **Left:** lesson list with ○ not started · ◔ in progress · ✓ complete
   - **Right:** video, article, quiz link, or assignment link

**Videos:**

- **YouTube / Vimeo / direct MP4:** watch, then **Mark complete** (direct video can auto-complete near 90% if no quiz is blocking)
- **Google Drive / Loom:** watch for the required time (progress bar), then **Mark complete**
- You cannot mark complete until any **required (gating) quizzes** earlier in the course are passed

**Articles:** read content → **Mark as complete** (same quiz gate rules)

**Quizzes:** **Take quiz** → answer questions → **Submit** → pass to complete the lesson (no manual “Mark done” on quiz lessons)

**Notes & tasks:** sidebar **My notes & tasks** — personal notes and a to-do list saved per course

**Assignments:** **Open assignment** → paste text or upload file → **Submit**

#### 3. Track skills

1. **Skill Gap** — radar chart + table (gaps vs your job role; learner1 is seeded as Data Analyst)
2. **Profile →** sidebar **Skills** (or `/profile/skills`) — rate skills 1–5, add new skills from catalog

#### 4. External learning

1. Sidebar **External** (or **My Learning → External** tab)
2. **Add item** — e.g. “Coursera: Advanced SQL”
3. Items appear in **Planned / In Progress / Completed** columns

#### 5. Certificates

1. Complete **100%** of a course (all lessons + gating quizzes if any)
2. **Avatar menu → Certificates** or **My Learning → Certificates**
3. **Download PDF** · open **Verify** link to share proof  
4. Anyone can check a certificate at:  
   `http://localhost:5173/verify/LMS-2026-XXXXXX`  
   (use the serial from your certificate)

#### 6. Profile & timeline

1. **Profile** → tabs:
   - **Info** — avatar upload, department, roles
   - **Timeline** — platform courses + external learning merged by date
   - **Badges & points** — gamification summary

#### 7. Leaderboard

**Leaderboard** in sidebar — top learners by points; your score shown at the bottom.

---

### Instructor — grade submissions

1. Log in as **instructor1@lms.local**
2. Sidebar **Instructor** → **Grading queue**
3. Review learner submissions → **Grade** → enter score and feedback
4. Learner receives a **notification**

Instructors also own seeded courses and can create content via API/admin (UI editor is API-backed).

---

### Manager — team oversight

1. Log in as **manager1@lms.local**
2. Sidebar **Manager**
3. **Team size / avg progress** — live from database (all employees for **admin**; direct reports + one level for **manager**)
4. **Team table** — every registered team member with progress and **last completion** timestamp
5. **Completion audit** — course completions with exact date/time
6. **Course progress heatmap** — employees × published courses (progress % per cell)
7. **Assign course** — top-right button → modal → select course + members → **Assign**
8. **Nudge** — reminder notification per report

Managers see direct reports (and one level down in the seed data). Admins see all active users.

---

### Admin — analytics & oversight

1. Log in as **admin@lms.local**
2. Sidebar **Admin**
3. View KPIs: users, active this week, completion rate, certificates
4. **Audit log** — recent system actions (login, register, etc.)
5. Full user/course control via **Django Admin:** http://localhost:8000/admin/

---

## Demo login accounts

All seeded passwords follow the pattern: `{role}1234`

| Role | Email | Password | What to try |
|------|-------|----------|-------------|
| **Learner** | learner1@lms.local | learner1234 | Courses, learn player, skill gap |
| **Learner** | learner2@lms.local … learner15@lms.local | learner1234 | More team members |
| **Manager** | manager1@lms.local | manager1234 | Team, assign, heatmap |
| **Instructor** | instructor1@lms.local | instructor1234 | Grading queue |
| **Admin** | admin@lms.local | admin1234 | Admin dashboard, Django admin |

**Sarah demo (learner1):** Data Analyst role, partial course progress, external learning item, SQL skill rated.

---

## Pages & navigation

| URL path | Page | Who |
|----------|------|-----|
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
| `/verify/:serial` | Public certificate check | **No login** |

---

## Roles & permissions

| Role | Can do |
|------|--------|
| **learner** | Enroll, learn, quizzes, assignments, skills, external log, certificates |
| **instructor** | Everything learner can + grade submissions for their courses |
| **manager** | Learner features + team view, assign courses, nudges, heatmap |
| **admin** | Full access + analytics, audit logs, Django admin |

A user can have **multiple roles** (e.g. manager + learner).

---

## 5-minute demo walkthrough

Use this script to demo the product:

1. **Login** as `learner1@lms.local` / `learner1234`
2. **Dashboard** → **Explore courses**
3. Open **SQL Mastery** → **Enroll** → **Start learning**
4. Watch a **YouTube** lesson → **Mark complete**
5. Open **SQL Knowledge Check** → **Take quiz** → pass
6. **Skill Gap** — show radar (SQL gap)
7. **Profile → Timeline** — mixed activity
8. **Logout** → login as `manager1@lms.local` / `manager1234`
9. **Manager** → team list → **Nudge** → **Assign course**
10. **Logout** → login as `admin@lms.local` / `admin1234` → **Admin** stats

Optional: open `/verify/LMS-2026-...` after a completed course for certificate proof.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Page blank / API errors | Ensure backend runs on port **8000** and frontend on **5173** |
| `Network Error` on login | Check `VITE_API_URL=http://localhost:8000` in frontend; CORS must allow 5173 |
| Docker not found | Install Docker Desktop, or use [Option B — Local](#option-b--local-no-docker-for-app) |
| `no such table` | Run `python manage.py migrate` then `python manage.py seed` |
| Lesson says “Not enrolled” | Open course → **Enroll now**, then open the lesson again |
| Certificate download fails | Install WeasyPrint in backend (Docker image includes it); complete course to 100% first |
| Redis warning on `/health/` | Normal without Redis; app still works for browsing and login |
| Hot reload not updating UI | Hard refresh: **Ctrl+Shift+R**; restart `npm run dev` |

---

## For developers

### Project structure

```
LMS/
├── docker-compose.yml    # Postgres, Redis, Mailpit, backend, frontend, Celery
├── seed.py               # Runs: python manage.py seed
├── README.md             # This file — setup + user guide
├── PHASES.md             # Technical phase breakdown
├── backend/              # Django API
│   ├── apps/accounts/    # Users, auth, RBAC
│   ├── apps/skills/      # Skills, job roles, gap
│   ├── apps/courses/     # Courses, video parser
│   ├── apps/learning/    # Enrollments, progress, quizzes
│   ├── apps/external/    # External learning
│   ├── apps/certificates/
│   ├── apps/gamification/
│   └── apps/manager/
└── frontend/             # React + Vite + Tailwind + Framer Motion
    └── src/pages/        # One page per feature
```

### Run tests

```bash
cd backend
pytest
```

### Environment variables (backend)

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATABASE_URL` | `postgres://lms:lms@localhost:5432/lms` | Database |
| `SECRET_KEY` | (change in prod) | JWT signing |
| `REDIS_URL` | `redis://localhost:6379/0` | Cache / Celery |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173` | React origin |
| `FRONTEND_URL` | `http://localhost:5173` | Certificate QR links |
| `ALLOWED_EMAIL_DOMAINS` | `sentientai.com,lms.local,test.local` | Who may register/login (prod: `sentientai.com` only) |
| `STORAGE_PATH` | `backend/storage` | Uploads & PDFs |

### API docs

Base URL: `http://localhost:8000/api/v1/`

Auth: `Authorization: Bearer <access_token>` (token from login response; stored in browser localStorage).

See `PHASES.md` for endpoint list per feature.

---

## License & support

Internal / educational use. For issues, check logs:

```bash
docker compose logs backend
docker compose logs frontend
```

---

**Quick links after startup**

- Website: http://localhost:5173  
- Login: http://localhost:5173/login  
- Learner demo: `learner1@lms.local` / `learner1234`
