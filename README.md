# 🤖 AI Job Outreach Agent

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python)
![Telegram](https://img.shields.io/badge/Telegram-Bot-blue?style=for-the-badge&logo=telegram)
![Groq](https://img.shields.io/badge/Groq-Llama%203.3%2070B-orange?style=for-the-badge)
![Gmail](https://img.shields.io/badge/Gmail-SMTP-red?style=for-the-badge&logo=gmail)
![RapidAPI](https://img.shields.io/badge/RapidAPI-JSearch-purple?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Fully Autonomous Job Application Agent — Controlled via Telegram**

*Searches real jobs • Finds HR emails • Writes AI emails • Sends resume • Tracks everything*

</div>

---

## 📌 What This Agent Does

This is a **fully autonomous AI-powered job outreach agent** built for **Junaidi Owais** — an M365 & Cloud Infrastructure Engineer. The agent:

1. 🔍 **Searches real jobs** from Naukri, LinkedIn, Glassdoor, Indeed via RapidAPI JSearch
2. 📧 **Finds real HR emails** using API data, Google search, and domain mapping
3. ✍️ **Writes personalized emails** using Groq AI (Llama 3.3 70B) — different for each company
4. 📤 **Sends emails via Gmail** with resume automatically attached
5. 🔁 **Follows up automatically** after 3 days
6. 🚫 **Never repeats** — companies contacted today are skipped tomorrow
7. 📊 **Tracks everything** in Excel with 3 sheets — All Applications, Platform Summary, Daily Stats
8. 📱 **Telegram controlled** — just send `/apply` and everything runs automatically

---

## 🏗️ Project Structure

```
ai-job-agent/
│
├── job_agent.py              # Main agent script
├── requirements.txt          # Python dependencies
├── vercel.json               # Vercel deployment config
├── .env.example              # Environment variables template
│
├── docs/
│   ├── WORKFLOW.md           # Detailed workflow documentation
│   └── API_SETUP.md          # API setup guide
│
├── screenshots/
│   ├── telegram_demo.png     # Telegram bot in action
│   ├── excel_report.png      # Excel tracker screenshot
│   └── email_sample.png      # Sample AI-generated email
│
└── .github/
    └── workflows/
        └── daily_run.yml     # GitHub Actions — runs daily at 9 AM IST
```

---

## ⚙️ Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Job Search** | RapidAPI JSearch | Real jobs from Naukri, LinkedIn, Glassdoor, Indeed |
| **AI Email Writer** | Groq Llama 3.3 70B | Personalized email per company |
| **Email Sender** | Gmail SMTP | Sends emails with resume attached |
| **Bot Interface** | Telegram Bot API | Control agent from phone |
| **Tracker** | Excel (openpyxl) | 3-sheet report — per platform stats |
| **Duplicate Check** | CSV + Set comparison | Never contact same company twice |
| **Follow-up** | Scheduled check | Auto follow-up after 3 days |

---

## 🚀 Quick Setup

### Step 1 — Clone Repository
```bash
git clone https://github.com/Dark-Knight07/ai-job-agent.git
cd ai-job-agent
```

### Step 2 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Configure API Keys

Open `job_agent.py` and fill in:

```python
RAPIDAPI_KEY   = "your_rapidapi_key"        # rapidapi.com
GROQ_API_KEY   = "your_groq_key"            # console.groq.com (free)
TELEGRAM_TOKEN = "your_bot_token"           # @BotFather on Telegram
TELEGRAM_CHAT  = "your_chat_id"             # @userinfobot on Telegram
GMAIL_ADDRESS  = "your@gmail.com"
GMAIL_APP_PASS = "xxxx xxxx xxxx xxxx"      # Google App Password
```

### Step 4 — Add Resume PDF
```
Place your resume PDF in the same folder as job_agent.py
Rename it to: Owais_Junaidi_Resume.pdf
```

### Step 5 — Subscribe to JSearch API (Free)
1. Go to → [rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch)
2. Click **"Subscribe to Test"** → Select **Free Plan**
3. Your RapidAPI key is now activated for JSearch ✅

### Step 6 — Run Agent
```bash
python job_agent.py
```

---

## 📱 Telegram Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/apply` | Start job search + send emails |
| `/status` | Today's stats |
| `/report` | Full summary + update Excel |
| `/stop` | Stop running agent |
| `/skip CompanyName` | Skip a company forever |
| `/help` | All commands |

---

## 🔑 API Keys Required

| API | Cost | Get Key |
|-----|------|---------|
| **RapidAPI JSearch** | Free (10 req/month) | [rapidapi.com](https://rapidapi.com) |
| **Groq AI** | Free (unlimited) | [console.groq.com](https://console.groq.com) |
| **Telegram Bot** | Free | [@BotFather](https://t.me/botfather) |
| **Gmail App Password** | Free | [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) |

---

## 📊 Excel Report Sheets

The agent generates `job_report.xlsx` with **3 sheets**:

1. **All Applications** — Every email sent with status (green = sent, red = failed)
2. **Platform Summary** — Total, Sent, Failed per platform (Naukri/LinkedIn/Glassdoor/Indeed)
3. **Daily Stats** — How many emails sent per day

---

## 🔄 How Duplicate Protection Works

```
Company contacted today
        ↓
Saved to job_tracker.csv
        ↓
Tomorrow → Agent loads all contacted companies
        ↓
These companies are SKIPPED automatically
        ↓
Only FRESH companies get emails ✅
```

Use `/skip CompanyName` to manually skip any company forever.

---

## 🔁 Follow-up System

- After sending an email, a **follow-up date** is saved (today + 3 days)
- Every time agent runs, it checks for due follow-ups
- If 3 days have passed → **automatic follow-up email** sent
- No resume attached in follow-up (polite nudge only)

---

## ⚡ Workflow Overview

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for detailed workflow diagram.

```
Telegram /apply
      ↓
JSearch API → Real jobs from all platforms
      ↓
Filter → Skip already contacted companies
      ↓
Groq AI → Write personalized email per company
      ↓
Gmail SMTP → Send email + attach resume
      ↓
Telegram → Real-time notification per email
      ↓
CSV + Excel → Update tracker
      ↓
3 days later → Auto follow-up
```

---

## 👤 About

Built for **Junaidi Owais** — M365 & Cloud Infrastructure Engineer  
📧 mdowais.dev@gmail.com  
🔗 [linkedin.com/in/owais-junodi-50a203397](https://linkedin.com/in/owais-junodi-50a203397)  
📍 Pune, Maharashtra, India

---

## 📄 License

MIT License — Free to use and modify.

---

<div align="center">
⭐ Star this repo if it helped you!
</div>
