# 🔄 Agent Workflow — Detailed Documentation

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    TELEGRAM BOT (Interface)                  │
│           User sends /apply from phone                       │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  STEP 1: FOLLOW-UP CHECK                     │
│   Load tracker → Find emails sent 3 days ago                │
│   → Send follow-up emails automatically                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│               STEP 2: DUPLICATE PROTECTION                   │
│   Load all previously contacted companies from CSV          │
│   Load manually skipped companies from skip list            │
│   These will be automatically skipped today                 │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                STEP 3: JOB SEARCH (RapidAPI)                 │
│                                                              │
│  Keywords:                    Platforms covered:            │
│  • Microsoft 365 Engineer     • Naukri.com                  │
│  • Exchange Online Admin      • LinkedIn                    │
│  • Cloud Infrastructure       • Glassdoor                   │
│  • IT Operations Analyst      • Indeed                      │
│  • Azure AD Engineer          • Google Jobs                 │
│  • M365 Administrator                                       │
│                                                              │
│  Returns: Company, Title, Platform, Apply URL,              │
│           Job Description, HR Email (if available)          │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 4: EMAIL RESOLUTION (3-step)              │
│                                                              │
│  1. API Data → HR email from job posting                    │
│       ↓ (if not found)                                      │
│  2. Google Search → "{Company} HR recruiter email"          │
│       ↓ (if not found)                                      │
│  3. Domain Map → careers@companyname.com                    │
│     (100+ known Indian IT company domains mapped)           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 5: AI EMAIL WRITING (Groq)                 │
│                                                              │
│  Model: Llama 3.3 70B Versatile (Free)                      │
│                                                              │
│  Input:  Company, HR Name, Role, Platform, Job Description  │
│  Output: Personalized subject + body (130 words max)        │
│                                                              │
│  Email Structure:                                            │
│  Para 1: Who am I + key achievement (40% phishing drop)    │
│  Para 2: Why this specific company + role fit               │
│  Para 3: CTA + contact info                                 │
│  Signature: Name, Phone, Email, LinkedIn                    │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│               STEP 6: GMAIL SEND (SMTP)                      │
│                                                              │
│  From: Junaidi Owais <mdowais.dev@gmail.com>                │
│  To: HR Email                                               │
│  Subject: AI-generated                                      │
│  Body: AI-generated personalized email                      │
│  Attachment: Owais_Junaidi_Resume.pdf                       │
│  Delay: 5 seconds between each email (anti-spam)            │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│            STEP 7: TELEGRAM NOTIFICATION                     │
│                                                              │
│  Real-time update per email:                                │
│  ✅ Company name                                             │
│  👤 HR name                                                  │
│  📧 Email address                                            │
│  💼 Role                                                     │
│  📌 Platform source                                         │
│  🔑 Email source (API/Google/Domain)                        │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│               STEP 8: TRACKER UPDATE                         │
│                                                              │
│  CSV: job_tracker.csv — All records                         │
│  Excel: job_report.xlsx — 3 sheets                          │
│    Sheet 1: All Applications (color coded)                  │
│    Sheet 2: Platform Summary (counts per platform)          │
│    Sheet 3: Daily Stats (emails per day)                    │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 9: FOLLOW-UP SCHEDULING                    │
│                                                              │
│  Follow-up date = Today + 3 days                            │
│  Saved in tracker                                           │
│  Next time agent runs → checks due follow-ups               │
│  Auto-sends polite follow-up email (no resume)              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Duplicate Prevention Flow

```
/apply received
     │
     ▼
Load job_tracker.csv
     │
     ▼
Extract all company names → contacted_set
Extract all emails → contacted_emails_set
     │
     ▼
Load skipped_companies.txt → skip_set
     │
     ▼
For each job found:
     │
     ├── Company in contacted_set? ──YES──► SKIP
     │
     ├── Email in contacted_emails? ──YES──► SKIP
     │
     └── NO → Process and send email
              → Add to contacted_set
              → Company skipped tomorrow ✅
```

---

## 📊 Excel Report Structure

### Sheet 1: All Applications
| Column | Description |
|--------|-------------|
| Date | When email was sent |
| Platform | Naukri / LinkedIn / Glassdoor / Indeed |
| Company | Company name |
| HR Name | HR person name (if found) |
| HR Email | Email address used |
| Role | Job title |
| Email Source | api / google / domain-known / domain-guess |
| Subject | Email subject line |
| Status | ✅ Sent / ❌ Failed |
| Follow-up Date | Scheduled follow-up date |
| Follow-up Sent | Yes / No |

### Sheet 2: Platform Summary
| Column | Description |
|--------|-------------|
| Platform | Source platform |
| Total | Total companies contacted |
| Sent | Successfully sent |
| Failed | Failed to send |
| Follow-ups Pending | Pending follow-ups |

### Sheet 3: Daily Stats
| Column | Description |
|--------|-------------|
| Date | Date |
| Total Sent | Emails sent that day |
| Total Failed | Emails failed that day |

---

## 🔑 Email Resolution Priority

```
Priority 1: Email from JSearch API job data
     ↓ (not found)
Priority 2: Google Search result
     ↓ (not found)
Priority 3: Known domain map (100+ companies)
     ↓ (not found)
Priority 4: Generated from company name slug
            e.g. "Tech Mahindra" → careers@techmahindra.com
```

---

## ⏰ Recommended Daily Schedule

```
Morning 9:00 AM → Send /apply on Telegram
                → Agent searches fresh jobs
                → Sends up to 10 emails
                → You get real-time notifications

After 3 Days   → Agent auto-sends follow-ups
                → You get Telegram confirmation

Weekly         → Send /report on Telegram
                → Review Excel tracker
                → See which platform gives best results
```

---

## 🛡️ Anti-Spam Protection

- **5 second delay** between each email
- **Daily limit** of 10 emails (configurable)
- **Never repeats** same company or email
- **Personalized content** per company (not bulk spam)
- **Gmail App Password** used (not main password)

---

## 📱 Telegram Bot Commands Reference

```
/start          → Welcome + status
/apply          → Run full agent (search + send)
/status         → Today's progress stats
/report         → Full summary + update Excel file
/stop           → Stop agent mid-run
/skip TCS       → Add TCS to permanent skip list
/help           → Show all commands
```

---

*Built with ❤️ for Junaidi Owais — M365 & Cloud Infrastructure Engineer*
