<p align="center">
  <img src="static/images/brand.svg" alt="PawBytes" height="72">
</p>

<h1 align="center">Paw-Connect</h1>

<p align="center"><b>One campus. One community. One connected experience.</b></p>

<p align="center">
  A Django campus portal for students and faculty — profiles, connections,<br>
  community posts, campus information and an AI study companion.
</p>



---

```text
CAMPUS ───── COMMUNITY ───── CLARITY
   │              │               │
   └── Paw-Connect brings it together ─┘
```

## About Paw-Connect

Paw-Connect brings scattered campus activities into a single, friendly web portal. Instead of relying only on notice boards, registers, result sheets, and separate conversations, users get role-based access to campus services and a shared community experience.

The project combines practical college workflows with a social campus layer:

- discover and connect with people across campus
- share profile updates and posts
- react to and comment on posts
- access role-aware campus information
- practise with Paw AI and receive instant AI feedback


---

## What is inside

| Area | Status | What it provides |
|---|:---:|---|
| Accounts & profiles | ✅ | Registration, login, profiles, avatars, roles, privacy and streaks |
| Campus community | ✅ | User discovery, connection requests, posts, reactions and comments |
| Paw AI | ✅ | Topic-based study questions and AI answer feedback |
| Notices | Planned | Campus announcements and notice-related workflows |
| Exams & results | Planned | Exam schedules and result-oriented modules |
| Attendance | Planned | Attendance mark/view workflows |

---

## Core experience

### Community
Profiles, campus discovery, connection requests, posts, likes, dislikes and a responsive comments dialog.

### Role-aware portal
Student, faculty and administrative experiences built around the needs of a college campus.

### Paw AI
A study assistant that helps students select a topic, receive practice questions and submit answers for AI feedback.

### Modern responsive UI
Django-rendered pages enhanced with HTML, CSS and JavaScript for desktop and mobile use.

---

## Screenshots

<div align="center">

### Home
<img src="Screenshots/Home.png" alt="Paw-Connect home page" width="850">

### About
<img src="Screenshots/About.png" alt="Paw-Connect about page" width="850">

### Paw AI
<img src="Screenshots/PawAI.png" alt="Paw AI study assistant" width="850">

### Login
<img src="Screenshots/Login.png" alt="Paw-Connect login page" width="850">

### Sign up
<img src="Screenshots/CreateUser.png" alt="Paw-Connect sign up page" width="850">

</div>

---

## Technology

- **Backend:** Django
- **API and serializers:** Django REST Framework
- **Templates:** Django templates
- **Frontend:** HTML, CSS and JavaScript
- **Local database:** SQLite
- **Production database:** PostgreSQL
- **AI:** External LLM/API integration
- **Security:** Cloudflare Turnstile
- **Static/production helpers:** WhiteNoise
- **Deployment:** Render-ready configuration

---

## Repository layout

```text
Paw-Connect/
├── accounts/       # authentication and account workflows
├── core/           # profiles, community, connections and posts
├── ai_assistant/   # Paw AI study assistant
├── exams/          # exams and results
├── notices/        # announcements
├── static/         # shared project assets
├── templates/      # project-level templates
├── Screenshots/    # project screenshots
├── Campus_Connect/ # Django settings and root URLs
├── manage.py
└── requirements.txt
```

Each Django app keeps its own templates and static files namespaced to avoid cross-app filename collisions.

---

## Run locally

### 1. Clone

```bash
git clone https://github.com/dp0000000004-eng/Paw-Connect.git
cd Paw-Connect
```

### 2. Create a virtual environment

**Windows**

```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create `.env` in the project root:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgresql://user:password@host:5432/paw_connect

AI_API_KEY=replace-with-your-provider-key

TURNSTILE_SITE_KEY=
TURNSTILE_SECRET_KEY=
TURNSTILE_ALLOWED_HOSTNAMES=localhost,127.0.0.1
```

Only expose public Turnstile values in templates; keep the secret key server-side.

> For production, set `DATABASE_URL` to a PostgreSQL connection string and run migrations in the deployment environment. The local SQLite configuration remains useful for development.

### 5. Prepare and run

```bash
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

---

## Cloudflare Turnstile

New browser visitors complete a Turnstile check before accessing the site. A successful server-side verification is stored in a signed, HTTP-only, secure browser cookie.

Configure:

- `TURNSTILE_SITE_KEY` — public widget/site key
- `TURNSTILE_SECRET_KEY` — private server-side secret
- `TURNSTILE_ALLOWED_HOSTNAMES` — comma-separated allowed hostnames

Use HTTPS in production and make sure the browser hostname is registered for the Turnstile widget.

---

## Project roadmap

- [x] Login and role-aware account flows
- [x] Profiles, connections and campus discovery
- [x] Community posts and comments
- [x] Paw AI study assistant
- [ ] Notices board completion and filtering
- [ ] Exam schedules and result workflows
- [ ] Attendance mark/view workflows
- [ ] Expanded mobile navigation and accessibility
- [ ] Notification experience

---

## Team workflow

### Branching

Never work directly on `main`.

```bash
git checkout main
git pull origin main
git checkout -b feature/<module-name>
```

Example branches:

- `feature/notices`
- `feature/attendance`
- `feature/exams`
- `feature/community`
- `feature/ai-assistant`

### Commit and pull request

```bash
git add .
git commit -m "Add Notice model and list view"
git push origin feature/<module-name>
```

Open a pull request against `main`, add a concise summary, and request review before merging.

### Working rules

- Keep app templates and static files namespaced.
- Pull `main` before starting new work.
- Ask the team instead of staying blocked for a long time.
- Never commit `.env`, virtual environments or `db.sqlite3`.
- Keep secrets out of source control and screenshots.

---

<div align="center">

Made with paws, patience and Python by **PawBytes** 🐾

</div>
