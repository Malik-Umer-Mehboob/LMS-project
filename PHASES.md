# LMS — All Phases Implementation Guide

This document explains **what each phase does** and **where the code lives** in the Django + React stack.

## Phase 1 — Foundation & Auth ✅

**What it does:** User registration, login (JWT), RBAC, profile, avatar upload, audit logs, **SentientAI email domain restriction**.

| Layer | Location |
|-------|----------|
| Models | `apps/accounts/models.py` — User, Department, Role |
| Policy | `apps/accounts/email_policy.py` — `ALLOWED_EMAIL_DOMAINS` |
| Middleware | `apps/core/middleware.py` — `EmailDomainAccessMiddleware` |
| API | `/api/v1/auth/*`, `/api/v1/users/*` |
| React | `LoginPage`, `RegisterPage`, `DashboardPage`, `ProfilePage` |

---

## Phase 2 — Skills & Skill-Gap ✅

**What it does:** Skill categories, skills catalog, job roles, required levels per role, self-rating, gap computation, radar chart.

| Layer | Location |
|-------|----------|
| Models | `apps/skills/models.py` |
| Logic | `apps/skills/services/skill_gap_service.py` — `gap = required − current` |
| API | `/api/v1/skills`, `/api/v1/job-roles`, `/api/v1/users/{id}/skill-gap` |
| React | `SkillsPage`, `SkillGapPage` (Chart.js radar) |
| Seed | `seed_content.py` — categories, skills, Data Engineer requirements |

---

## Phase 3 — Courses & Video Parser ✅

**What it does:** Tracks, courses, modules, lessons; parses YouTube/Vimeo/Drive/Loom/direct URLs without external APIs.

| Layer | Location |
|-------|----------|
| Models | `apps/courses/models.py` |
| Parser | `apps/courses/services/video_link_parser.py` |
| API | `/api/v1/courses`, `/api/v1/lessons/preview-video`, `/api/v1/search` |
| React | `CoursesPage`, `CourseDetailPage` |
| Tests | `tests/test_video_parser.py` |
| Seed | 3 demo courses with real video providers |

---

## Phase 4 — Enrollment & Progress ✅

**What it does:** Enroll, track lesson progress, quizzes, assignments, file submissions, completion timestamps, quiz gates, course workspace.

| Layer | Location |
|-------|----------|
| Models | `apps/learning/models.py` — `Enrollment.completed_at`, `CourseNote`, `CourseTodo` |
| Progress | `apps/learning/services/progress_service.py` — recalculates % on complete |
| Quiz gate | `apps/learning/services/quiz_gate_service.py` — blocks mark-complete until gating quizzes pass |
| API | `/api/v1/courses/{id}/enroll`, `/api/v1/lessons/{id}/complete`, `/api/v1/courses/{id}/workspace` |
| React | `MyLearningPage`, `LearnPlayerPage`, `CourseWorkspacePanel` |

---

## Phase 5 — External Learning ✅

**What it does:** Log Coursera/books/projects; attach skills (bumps self-rating); learning timeline.

| Layer | Location |
|-------|----------|
| Models | `apps/external/models.py` |
| API | `/api/v1/users/me/external-learning`, `.../learning-timeline` |

---

## Phase 6 — Certificates ✅

**What it does:** On 100% completion + gating quizzes → PDF via WeasyPrint + QR verification page.

| Layer | Location |
|-------|----------|
| Models | `apps/certificates/models.py` |
| Task | `apps/certificates/tasks.py` — `generate_certificate()` |
| Template | `templates/certificates/certificate.html` |
| API | `/api/v1/certificates/me`, `/api/v1/verify/{serial}` |
| React | `VerifyPage` (public, no login) |

---

## Phase 7 — Manager Dashboard ✅

**What it does:** Live team metrics, course assignment modal, completion audit, course progress heatmap, nudges.

| Layer | Location |
|-------|----------|
| API | `/api/v1/manager/team`, `/api/v1/manager/team/overview`, `/api/v1/manager/team/completions`, `/api/v1/manager/assignments`, `/api/v1/manager/reports/course-progress-heatmap` |
| React | `ManagerPage` |

---

## Phase 8 — Gamification ✅

**What it does:** Points ledger, badges, notifications, leaderboard, auto-assignment rules.

| Layer | Location |
|-------|----------|
| Models | `apps/gamification/models.py` |
| Logic | `apps/gamification/services.py` |
| API | `/api/v1/leaderboard`, `/api/v1/notifications` |
| Docker | `celery` service in `docker-compose.yml` |
| React | `LeaderboardPage` |

---

## Phase 9 — Admin Analytics ✅

**What it does:** KPI overview, audit log viewer.

| Layer | Location |
|-------|----------|
| API | `/api/v1/admin/analytics/overview`, `/api/v1/admin/audit-logs` |
| React | `AdminPage` |

---

## Phase 10 — Hardening ✅

**What it does:** Security headers (CSP allows video embeds), `/ready` storage check, Celery worker.

| Layer | Location |
|-------|----------|
| Middleware | `apps/core/middleware.py` |
| Health | `/health/`, `/ready/` |

---

## Run everything

```bash
docker compose up -d --build
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py migrate learning   # CourseNote / CourseTodo
docker compose exec backend python manage.py seed
```

Open http://localhost:5173 — login as `learner1@lms.local` / `learner1234`.
