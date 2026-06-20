# Share this LMS with a friend (Docker)

Give your friend the **whole `LMS` folder** (USB, Google Drive, GitHub, or ZIP). They only need **Docker Desktop** — no Python or Node install required.

---

## What you send

### Option 1 — ZIP file (easiest)

On your PC, from the project folder:

**Windows (PowerShell):**

```powershell
cd d:\LMS
.\scripts\package-for-friend.ps1
```

This creates `LMS-share.zip` on your Desktop. Send that file.

### Option 2 — GitHub

```bash
git init
git add .
git commit -m "LMS project"
git remote add origin https://github.com/YOUR_USER/lms.git
git push -u origin main
```

Send your friend the repo link. They run:

```bash
git clone https://github.com/YOUR_USER/lms.git
cd lms
```

### Option 3 — USB / cloud folder

Copy the entire `LMS` folder, but **exclude** these (they are large or recreated automatically):

- `frontend/node_modules`
- `backend/__pycache__` / `.pytest_cache`
- `backend/db.sqlite3` / `backend/test.db`
- `.git` (optional)

---

## What your friend needs

| Requirement | Download |
|-------------|----------|
| **Docker Desktop** | https://www.docker.com/products/docker-desktop/ |
| Windows 10/11 or Mac | 8 GB RAM recommended |
| Ports free | 5173, 8000, 5432 (or stop other apps using them) |

---

## Friend: step-by-step (5 minutes)

### 1. Install Docker Desktop

- Install and **start** Docker Desktop  
- Wait until it says **Docker is running**

### 2. Unzip / open the project

Example: `C:\Users\Friend\Downloads\LMS` or `~/lms`

### 3. One-time setup file (optional)

Copy environment template (if `.env` is missing):

```bash
# Windows PowerShell — inside LMS folder
copy .env.example .env

# Mac / Linux
cp .env.example .env
```

Default settings work for most people (`localhost`).

### 4. Start the system

Open terminal in the **LMS** folder:

```bash
docker compose up -d --build
```

**First run takes 5–15 minutes** (downloads images, installs npm packages, builds apps).

Watch progress:

```bash
docker compose logs -f
```

Press `Ctrl+C` to stop watching logs (containers keep running).

### 5. Open the website

| What | URL |
|------|-----|
| **LMS website** | http://localhost:5173 |
| Login page | http://localhost:5173/login |

### 6. Log in (demo accounts)

| Role | Email | Password |
|------|-------|----------|
| Learner | learner1@lms.local | learner1234 |
| Manager | manager1@lms.local | manager1234 |
| Instructor | instructor1@lms.local | instructor1234 |
| Admin | admin@lms.local | admin1234 |

Demo data (courses, users, skills) is loaded **automatically** on first start.

### 7. Stop when done

```bash
docker compose down
```

To start again later (faster, no rebuild):

```bash
docker compose up -d
```

---

## Full user guide

How to use every page (courses, quizzes, manager, etc.): see **[README.md](README.md)**

---

## Troubleshooting (for your friend)

| Problem | Solution |
|---------|----------|
| `docker: command not found` | Install Docker Desktop and restart the terminal |
| Port already in use | Stop other apps on 5173/8000, or change ports in `docker-compose.yml` |
| Build fails on `npm install` | Run `docker compose build --no-cache frontend` |
| Login fails / network error | Wait 1–2 min after start; check backend: http://localhost:8000/health/ |
| Blank page | Hard refresh `Ctrl+Shift+R`; check `docker compose ps` all services **Up** |
| Reset everything | `docker compose down -v` then `docker compose up -d --build` (deletes DB data) |

Check logs:

```bash
docker compose logs backend
docker compose logs frontend
```

---

## Share on same Wi‑Fi (optional)

If your friend opens **your** PC’s LMS from their laptop:

1. Find your IP: `ipconfig` (Windows) → e.g. `192.168.1.10`
2. Edit `.env`:

```env
VITE_API_URL=http://192.168.1.10:8000
CORS_ALLOWED_ORIGINS=http://192.168.1.10:5173,http://localhost:5173
ALLOWED_HOSTS=localhost,127.0.0.1,backend,192.168.1.10,*
```

3. Restart: `docker compose up -d --build`
4. Friend opens: `http://192.168.1.10:5173`  
5. Allow ports in **Windows Firewall** if blocked

---

## Quick reference card (print or send in chat)

```
LMS — Docker quick start
────────────────────────
1. Install Docker Desktop
2. Unzip LMS folder
3. cd LMS
4. docker compose up -d --build
5. Open http://localhost:5173
6. Login: learner1@lms.local / learner1234
7. Stop: docker compose down
```

---

Questions? Share **README.md** and this file together.
