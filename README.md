<div align="center">

#  PawConnect

### One portal for students, faculty & admin — with an AI study assistant

Attendance registers, notice boards aur result sheets ko ek hi jagah le aaya.

[![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Render](https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://render.com/)

**[🚀 Live Demo](...)** · **[🤖 Paw AI](#-paw-ai--study-assistant)** · **[⚙️ Setup](#️-run-it-locally)**

![Paw AI Chat](Screenshots/PawAI.png)

</div>

---

## ✨ What it does

| Feature | Kiske liye |
| --- | --- |
| 🔐 Role-based login | Student / Faculty / Admin |
| 📢 Notices | Poora college, ek jagah |
| 📝 Exams & results | Student aur faculty |
| 🤖 Paw AI study assistant | Practice questions + instant feedback |
| 👥 Community | Students ke posts aur profiles |

## 🤖 Paw AI — Study Assistant

1. Student topic chunta hai — DBMS, OOP, Networking, IoT...
2. Django AI API ko call karke practice question banata hai
3. Student answer likhta hai
4. AI usi answer pe feedback deta hai, aur sab save ho jata hai

> Exam se pehle ratta nahi, practice. Yahi Paw AI ka kaam hai.

## 🛠️ Tech Stack

- **Backend:** Django + Django REST Framework
- **Frontend:** Django Templates + HTML + CSS + JavaScript
- **Database:** PostgreSQL
- **AI:** External LLM API
- **Deployment:** Render
- **Security:** Cloudflare Turnstile, login-required views, API throttling

## ⚙️ Run it locally

```bash
git clone https://github.com/dp0000000004-eng/Paw-Connect.git
cd Paw-Connect
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

`.env` file me apni API key rakho:

```env
NVIDIA_AI_API_KEY=your_key_here
```

## 👥 Team PawBytes

5th Semester major project — Diploma in Computer Engineering & IoT,
Government Polytechnic Angul.

---

<div align="center">

**Pasand aaya to ek ⭐ de dena, feedback usse bhi zyada khushi dega.**

Made with ❤️ by Team PawBytes

</div>