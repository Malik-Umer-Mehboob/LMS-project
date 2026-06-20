# 📚 Data LMS — Self-Run Guide & Feature Walkthrough

---

## 🚀 How to Run It Yourself (Next Time)

> You need **2 terminals** open — one for backend, one for frontend.

### Terminal 1 — Backend (Django)

```powershell
cd "c:\Users\xeesh\OneDrive\Desktop\Downloads\LMS_riz\LMS\backend"
python manage.py runserver 0.0.0.0:8000
```

### Terminal 2 — Frontend (React/Vite)

```powershell
cd "c:\Users\xeesh\OneDrive\Desktop\Downloads\LMS_riz\LMS\frontend"
npm run dev
```

### Open in Browser

| What | URL |
|------|-----|
| 🌐 Website | http://localhost:5173 |
| ⚙️ API | http://localhost:8000/api/v1/ |
| 🔧 Django Admin | http://localhost:8000/admin/ |

### To Stop

Press **Ctrl + C** in both terminals.

---

### ⚠️ Only needed once (already done — don't repeat)

```powershell
# Install Python packages
pip install -r backend/requirements.txt

# Set up database
python backend/manage.py migrate

# Load demo data
python backend/manage.py seed
```

> If database ever gets corrupted, delete `backend/db.sqlite3` and re-run the 3 commands above.

---

## 🔐 SentientAI access (production)

Only **@sentientai.com** employee emails may register, sign in, and use the app (enforced on API + login/register).

For local demo, `.env` also allows `lms.local` and `test.local`:

```env
ALLOWED_EMAIL_DOMAINS=sentientai.com,lms.local,test.local
```

Production: set `ALLOWED_EMAIL_DOMAINS=sentientai.com` only.

---

## 🔑 Demo Login Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@lms.local | admin1234 |
| Learner | learner1@lms.local | learner1234 |
| Learner (15 accounts) | learner2–15@lms.local | learner1234 |
| Manager | manager1@lms.local | manager1234 |
| Instructor | instructor1@lms.local | instructor1234 |

---

## 🎯 What This App Does — Full Feature Walkthrough

This is a **Learning Management System (LMS)** designed for **data teams** (Data Engineers, Analysts, BI Developers). Think of it like an internal Udemy/Coursera for a company.

---

## 👤 Roles & Who Can Do What

There are **4 roles**. A user can have multiple roles.

```
Learner → can learn
Instructor → can learn + grade submissions
Manager → can learn + manage their team
Admin → can do everything
```

---

## 🎓 LEARNER — What they can do

Login: `learner1@lms.local` / `learner1234`

### 1. Browse & Enroll in Courses
- Go to **Courses** in the sidebar
- Search/filter the course catalog
- Click a course → read description + syllabus
- Click **"Enroll Now"** to join
- Demo courses seeded:
  - SQL Mastery for Data Analysts
  - Building Data Pipelines with Airflow
  - Dimensional Modeling & Data Warehousing

### 2. Take Lessons (Lesson Player)
- Go to **My Learning** → pick a course → **Continue**
- Sidebar shows lesson list with status icons:
  - `○` = Not started
  - `◔` = In progress
  - `✓` = Complete
- Lesson types:
  - **Video** (YouTube/Vimeo/Drive/Loom) → watch → Mark Complete *(blocked until required quizzes earlier in the course are passed)*
  - **Article** → read → Mark Complete *(same quiz rules)*
  - **Quiz** → must **pass** the quiz to complete the lesson (no manual Mark Done)
  - **Assignment** → write text or upload a file → Submit
- **My notes & tasks** (sidebar): personal notes + to-do list per course (also on course detail when enrolled)
- **My Learning** shows **completion date/time** when a course is finished

### 3. Track Skills (Skill Gap)
- Go to **Skill Gap** — shows a **radar chart** comparing your skills vs. your job role's requirements
- Go to **Profile → Skills** — self-rate each skill 1–5
- Add skills from the catalog to your profile

### 4. External Learning Board
- Go to **External** in sidebar
- Log learning done outside the platform (Coursera, YouTube, books, projects)
- Kanban board with 3 columns: **Planned → In Progress → Completed**

### 5. Certificates
- Complete **100% of a course** (all lessons + quizzes)
- Go to **Avatar → Certificates** or **My Learning → Certifications**
- **Download PDF certificate**
- Share a public verify link: `http://localhost:5173/verify/LMS-2026-XXXXXX`

### 6. Gamification
- Earn **points** for completing lessons, quizzes, etc.
- Earn **badges** for milestones
- Check **Leaderboard** to see ranking vs. other learners

### 7. Profile & Timeline
- Upload avatar
- View **Timeline** — all your learning activity in chronological order (platform + external)
- See your badges and points summary

### 8. Notifications
- 🔔 Bell icon in header — updates every 30 seconds
- Get notified when: assignment graded, course assigned, nudge from manager

---

## 🏫 INSTRUCTOR — What they can do

Login: `instructor1@lms.local` / `instructor1234`

> Everything a Learner can do **PLUS:**

### Grade Submissions
- Go to **Instructor** in sidebar → **Grading Queue**
- See all assignment submissions from learners in their courses
- Click **Grade** → enter score (0–100) + feedback comment
- Learner gets a **notification** with their grade

> ⚠️ Instructors **own** specific courses. They can only grade submissions for courses they teach.

---

## 👔 MANAGER — What they can do

Login: `manager1@lms.local` / `manager1234`

> Everything a Learner can do **PLUS:**

### 1. View Team Progress (live data)
- Go to **Manager** in sidebar
- **Team size** and **avg progress** from the database (not hardcoded)
- **Team table**: all registered employees (admin sees everyone; manager sees reports + one level down)
- Progress bars + **last completion** timestamp per person

### 2. Completion audit
- Table of course completions with **exact date/time** for manager/admin audit

### 3. Course progress heatmap
- Grid: **employees × published courses**
- Each cell shows enrollment progress % (updates when new courses or users are added)

### 4. Assign Courses
- Click **Assign course** (top right) → modal
- Select course + team members → **Assign**
- Learners are enrolled and notified

### 5. Send Nudges
- Click **Nudge** next to a team member
- Sends them a reminder notification to keep learning

---

## 🔧 ADMIN — What they can do

Login: `admin@lms.local` / `admin1234`

> Everything everyone else can do **PLUS:**

### 1. Admin Dashboard
- Go to **Admin** in sidebar
- KPI cards: Total Users, Active This Week, Completion Rate, Certificates Issued

### 2. Audit Log
- See all recent system actions: logins, registrations, enrollments, etc.
- Useful for compliance and security monitoring

### 3. Django Admin Panel
- Go to http://localhost:8000/admin/
- Full CRUD control over everything in the database:
  - **Add/edit/delete courses, lessons, users**
  - Manage roles, skills, job roles
  - View all enrollments, submissions, certificates

> 💡 **To add a new course**: Use Django Admin → Courses → Add Course → fill in title, slug, description, instructor → Save. Then add Sections and Lessons under it.

---

## 📋 All Pages / URLs

| URL | Page | Who Can Access |
|-----|------|----------------|
| `/login` | Sign In | Everyone |
| `/register` | Create Account | New users |
| `/dashboard` | Home with shortcuts | Logged in |
| `/courses` | Course catalog | All |
| `/courses/:slug` | Course detail + enroll | All |
| `/learn/:slug/:lessonId` | Lesson player | Enrolled learners |
| `/my-learning` | Your enrollments | Learners |
| `/my-learning/external` | External Kanban board | Learners |
| `/my-learning/certifications` | Download certificates | Learners |
| `/profile` | Profile, timeline, badges | All |
| `/profile/skills` | Rate your skills | All |
| `/profile/skill-gap` | Radar chart + gap table | All |
| `/leaderboard` | Points ranking | All |
| `/manager` | Team management | Manager, Admin |
| `/instructor` | Grading queue | Instructor, Admin |
| `/admin` | Analytics dashboard | Admin only |
| `/verify/:serial` | Public certificate check | **No login needed** |

---

## ❓ FAQ

**Q: Can I add my own courses?**
A: Yes — via Django Admin at http://localhost:8000/admin/ → login as admin → Courses → Add Course.

**Q: What if I reset / want fresh demo data?**
```powershell
cd backend
del db.sqlite3
python manage.py migrate
python manage.py seed
```

**Q: Why is email not working?**
A: Email requires Mailpit (a Docker service). For local dev without Docker, email just silently fails — the app still works fine.

**Q: Redis/Celery warnings?**
A: Normal without running Redis. Background tasks (like scheduled emails) won't run, but all core features work fine.
