"""
╔══════════════════════════════════════════════════════════════════╗
║   AUTONOMOUS JOB AGENT — Junaidi Owais                          ║
║   RapidAPI JSearch + Groq AI + Gmail + Telegram + Excel         ║
╚══════════════════════════════════════════════════════════════════╝

SETUP (run once):
    python -m pip install requests openpyxl

RUN:
    python job_agent.py

TELEGRAM COMMANDS:
    /apply   — Start applying to jobs now
    /status  — Today's stats
    /report  — Full summary + Excel update
    /stop    — Stop current run
    /help    — All commands
    /skip X  — Skip a specific company forever
"""

import smtplib, json, csv, os, re, time, requests, threading
import openpyxl
from openpyxl.styles  import Font, PatternFill, Alignment, Border, Side
from email.mime.multipart import MIMEMultipart
from email.mime.text      import MIMEText
from email.mime.base      import MIMEBase
from email                import encoders
from datetime             import datetime, timedelta

# ============================================================
#  ⚙️  CONFIGURATION
# ============================================================
RAPIDAPI_KEY   = os.environ.get("RAPIDAPI_KEY",   "your_rapidapi_key")
GROQ_API_KEY   = os.environ.get("GROQ_API_KEY",   "your_groq_key")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "your_telegram_token")
TELEGRAM_CHAT  = os.environ.get("TELEGRAM_CHAT",  "your_chat_id")
GMAIL_ADDRESS  = os.environ.get("GMAIL_ADDRESS",  "your@gmail.com")
GMAIL_APP_PASS = os.environ.get("GMAIL_APP_PASS", "your_app_password")
RESUME_PATH    = "Place your PDF File Location"
DAILY_LIMIT    = 10
FOLLOWUP_DAYS  = 3
LOCATION       = "Pune, India"

SEARCH_KEYWORDS = [
    "Microsoft 365 Engineer",
    "Exchange Online Administrator",
    "Cloud Infrastructure Engineer",
    "IT Operations Analyst",
    "Azure AD Engineer",
    "M365 Administrator",
]

CANDIDATE = {
    "name"    : "Junaidi Owais",
    "title"   : "M365 & Cloud Infrastructure Engineer",
    "email"   : "mdowais.dev@gmail.com",
    "phone"   : "+91-7420008856",
    "linkedin": "linkedin.com/in/owais-junodi-50a203397",
}

# Files
TRACKER_CSV  = "job_tracker.csv"
EXCEL_FILE   = "job_report.xlsx"
SKIP_FILE    = "skipped_companies.txt"
TRACKER_FIELDS = [
    'date','platform','company','hr_name','hr_email','role',
    'email_source','subject','status','followup_date','followup_sent'
]

# ============================================================
#  📱  TELEGRAM
# ============================================================

TG_BASE       = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
last_update   = 0
agent_running = False
stop_flag     = False

def tg_send(text, parse_mode="Markdown"):
    try:
        requests.post(f"{TG_BASE}/sendMessage", json={
            "chat_id": TELEGRAM_CHAT, "text": text, "parse_mode": parse_mode,
        }, timeout=10)
    except Exception as e:
        print(f"[TG] {e}")

def tg_updates(offset=0):
    try:
        r = requests.get(f"{TG_BASE}/getUpdates",
                         params={"offset": offset, "timeout": 30}, timeout=35)
        return r.json().get("result", [])
    except:
        return []

def tg_handle(text):
    global agent_running, stop_flag
    parts = text.strip().split()
    cmd   = parts[0].lower() if parts else ""

    if cmd == "/start":
        tg_send(
            "👋 *Assalam-o-Alaikum Owais!*\n\n"
            "Main tumhara *AI Job Agent* hoon! 🤖\n\n"
            "Main automatically:\n"
            "🔍 Jobs dhundta hoon — Naukri, LinkedIn, Glassdoor, Indeed\n"
            "📧 HR emails dhundta hoon\n"
            "✍️ Personalized emails likhta hoon\n"
            "📤 Resume attach karke bhejta hoon\n"
            "🔁 3 din baad follow-up karta hoon\n"
            "📊 Excel report update karta hoon\n\n"
            "📋 *Commands:*\n"
            "/apply — Start karo abhi!\n"
            "/status — Aaj ka progress\n"
            "/report — Full summary\n"
            "/stop — Band karo\n"
            "/help — Sab commands"
        )

    elif cmd == "/help":
        tg_send(
            "📋 *Available Commands:*\n\n"
            "/apply — Jobs dhundho aur emails bhejo\n"
            "/status — Aaj ka stats dekho\n"
            "/report — Full tracker + Excel update\n"
            "/stop — Agent band karo\n"
            "/skip `Company Name` — Company forever skip karo\n"
            "/start — Welcome message\n\n"
            f"⚙️ *Settings:*\n"
            f"📍 Location: {LOCATION}\n"
            f"📧 Daily limit: {DAILY_LIMIT} emails\n"
            f"🔁 Follow-up: {FOLLOWUP_DAYS} days\n"
            f"🔑 APIs: JSearch (RapidAPI) + Groq AI"
        )

    elif cmd == "/apply":
        if agent_running:
            tg_send("⚠️ Agent pehle se chal raha hai! /stop bhejo phir /apply karo.")
        else:
            stop_flag = False
            tg_send(
                "🚀 *Job Agent Start Ho Gaya!*\n\n"
                f"🔍 Keywords: {len(SEARCH_KEYWORDS)} roles\n"
                f"📍 Location: {LOCATION}\n"
                f"📧 Max emails: {DAILY_LIMIT}\n\n"
                "Har email ke baad update milega! ✉️"
            )
            threading.Thread(target=run_agent, daemon=True).start()

    elif cmd == "/stop":
        stop_flag     = True
        agent_running = False
        tg_send("⏹️ *Agent Ruk Gaya!*\n/status bhejo progress dekhne ke liye.")

    elif cmd == "/status":
        send_status()

    elif cmd == "/report":
        generate_excel()
        send_report()

    elif cmd == "/skip" and len(parts) > 1:
        company = " ".join(parts[1:])
        add_skip(company)
        tg_send(f"✅ *{company}* ko skip list mein add kar diya!\nAb kabhi contact nahi hoga.")

    else:
        tg_send(f"❓ `{text}` samajh nahi aaya.\n/help bhejo commands dekhne ke liye.")

def send_status():
    rows  = load_tracker()
    today = datetime.now().strftime('%Y-%m-%d')
    t     = [r for r in rows if r.get('date','').startswith(today)]
    sent  = sum(1 for r in t if r.get('status')=='Sent')
    fail  = sum(1 for r in t if r.get('status')=='Failed')
    by_p  = {}
    for r in t:
        p = r.get('platform','?')
        by_p[p] = by_p.get(p, 0) + 1
    p_str = "\n".join(f"  • {p}: {c}" for p,c in by_p.items()) or "  Abhi kuch nahi"
    tg_send(
        f"📊 *Aaj Ka Report ({today})*\n\n"
        f"✅ Emails sent: *{sent}*\n"
        f"❌ Failed: *{fail}*\n"
        f"📌 Total: *{len(t)}*\n\n"
        f"🗂 Platform wise:\n{p_str}"
    )

def send_report():
    rows = load_tracker()
    if not rows:
        tg_send("📊 Abhi koi data nahi! /apply karo pehle.")
        return
    sent  = sum(1 for r in rows if r.get('status')=='Sent')
    fail  = sum(1 for r in rows if r.get('status')=='Failed')
    fu    = sum(1 for r in rows if r.get('followup_sent')=='No' and r.get('status')=='Sent')
    by_p  = {}
    for r in rows:
        p = r.get('platform','?')
        by_p[p] = by_p.get(p, 0) + 1
    p_str   = "\n".join(f"  • {p}: {c}" for p,c in by_p.items())
    recent  = "\n".join(f"  • {r['company'][:20]} [{r.get('platform','?')}] → {r.get('status','?')}"
                        for r in reversed(rows[-5:]))
    tg_send(
        f"📈 *Full Report — Junaidi Owais*\n\n"
        f"📧 Total sent: *{sent}*\n"
        f"❌ Failed: *{fail}*\n"
        f"🔁 Follow-ups pending: *{fu}*\n\n"
        f"📌 *Platform wise:*\n{p_str}\n\n"
        f"🕐 *Last 5:*\n{recent}\n\n"
        f"📊 Excel: `{EXCEL_FILE}` updated!"
    )

# ============================================================
#  🔍  RAPIDAPI — JSEARCH (Google Jobs Data)
# ============================================================

JSEARCH_HOST = "jsearch.p.rapidapi.com"

def jsearch_jobs(keyword, location, page=1):
    """Fetch real jobs from JSearch API (Google Jobs backend)"""
    url     = "https://jsearch.p.rapidapi.com/search"
    headers = {
        "X-RapidAPI-Key" : RAPIDAPI_KEY,
        "X-RapidAPI-Host": JSEARCH_HOST,
    }
    params = {
        "query"         : f"{keyword} in {location}",
        "page"          : page,
        "num_pages"     : 1,
        "date_posted"   : "week",   # Only last 7 days — fresh jobs!
        "employment_types": "FULLTIME,CONTRACTOR",
    }
    try:
        res  = requests.get(url, headers=headers, params=params, timeout=20)
        data = res.json()
        if data.get("status") == "OK":
            return data.get("data", [])
        else:
            print(f"[JSearch] Error: {data.get('message','Unknown')}")
            return []
    except Exception as e:
        print(f"[JSearch] {e}")
        return []


def parse_jsearch(item):
    """Parse JSearch result into standard job dict"""
    company    = item.get("employer_name", "").strip()
    title      = item.get("job_title", "").strip()
    platform   = item.get("job_publisher", "Naukri").strip()
    apply_url  = item.get("job_apply_link", "").strip()
    hr_email   = item.get("employer_company_type", "")  # Sometimes has contact
    city       = item.get("job_city", "")
    country    = item.get("job_country", "")
    desc       = item.get("job_description", "")[:500]
    posted     = item.get("job_posted_at_datetime_utc", "")

    # Try to extract email from description
    emails     = re.findall(r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b', desc)
    skip_doms  = {'example.com','gmail.com','yahoo.com','hotmail.com','naukri.com',
                  'linkedin.com','glassdoor.com','google.com','indeed.com'}
    real_email = next((e for e in emails if e.split('@')[-1].lower() not in skip_doms), "")

    if company and title:
        return {
            "company"  : company,
            "title"    : title,
            "platform" : platform,
            "url"      : apply_url,
            "hr_name"  : "Hiring Team",
            "hr_email" : real_email,
            "location" : f"{city}, {country}",
            "desc"     : desc,
            "posted"   : posted,
        }
    return None


def fetch_all_jobs():
    """Fetch jobs from all keywords using JSearch"""
    all_jobs = []
    tg_send("🔍 *Searching jobs via JSearch API...*\n_(Real data from Naukri, LinkedIn, Glassdoor, Indeed)_")

    for kw in SEARCH_KEYWORDS:
        if stop_flag: break
        tg_send(f"  🔎 `{kw}` in {LOCATION}...")
        for page in range(1, 3):   # 2 pages per keyword
            items = jsearch_jobs(kw, LOCATION, page)
            for item in items:
                job = parse_jsearch(item)
                if job:
                    all_jobs.append(job)
            time.sleep(1)
        tg_send(f"  ✅ Found {len(all_jobs)} jobs so far")
        time.sleep(2)

    # Deduplicate by company name
    seen, unique = set(), []
    for job in all_jobs:
        key = job['company'].lower().strip()
        if key and key not in seen:
            seen.add(key)
            unique.append(job)

    return unique


# ============================================================
#  📧  EMAIL RESOLUTION
# ============================================================

DOMAINS = {
    "infosys":"infosys.com","tcs":"tcs.com","wipro":"wipro.com",
    "hcl":"hcltech.com","cognizant":"cognizant.com",
    "tech mahindra":"techmahindra.com","ltimindtree":"ltimindtree.com",
    "capgemini":"capgemini.com","accenture":"accenture.com","ibm":"ibm.com",
    "mphasis":"mphasis.com","persistent":"persistent.com",
    "hexaware":"hexaware.com","dxc":"dxc.com","ntt data":"nttdata.com",
    "kyndryl":"kyndryl.com","unisys":"unisys.com","birlasoft":"birlasoft.com",
    "zensar":"zensar.com","ust":"ust.com","niit":"niit.com",
    "atos":"atos.net","fujitsu":"fujitsu.com","mastech":"mastech.com",
    "infosys bpm":"infosys.com","hcl tech":"hcltech.com",
    "oracle":"oracle.com","sap":"sap.com","microsoft":"microsoft.com",
    "amazon":"amazon.com","google":"google.com","dell":"dell.com",
    "hp":"hp.com","cisco":"cisco.com","vmware":"vmware.com",
    "ntt":"nttdata.com","l&t":"larsentoubro.com",
    "mindtree":"ltimindtree.com","morganstanley":"morganstanley.com",
    "jpmorgan":"jpmorgan.com","deutsche":"db.com",
    "publicis":"publicissapient.com",
}

def extract_email(text):
    skip   = {'naukri.com','linkedin.com','gmail.com','yahoo.com','hotmail.com',
               'google.com','example.com','w3.org','sentry.io','glassdoor.com',
               'indeed.com','ziprecruiter.com','cloudflare.com','microsoft.com',
               'facebook.com','apple.com','adobe.com','dropbox.com'}
    emails = re.findall(r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b', text)
    for e in emails:
        if e.split('@')[-1].lower() not in skip and len(e.split('@')[-1]) > 4:
            return e.lower()
    return None

def google_email(company):
    """Google search for HR email"""
    try:
        q   = f'"{company}" HR recruiter careers email site:linkedin.com OR site:naukri.com'
        res = requests.get(
            f"https://www.google.com/search?q={requests.utils.quote(q)}",
            headers={"User-Agent":"Mozilla/5.0"},
            timeout=10
        )
        email = extract_email(res.text)
        time.sleep(2)
        return email
    except:
        return None

def domain_email(company):
    """Build HR email from known domain map"""
    low = company.lower()
    for key, domain in DOMAINS.items():
        if key in low:
            return f"careers@{domain}", "domain-known"
    slug = re.sub(r'[^a-z0-9]','', low)[:20]
    return f"careers@{slug}.com", "domain-guess"

def resolve_email(company, hr_email_from_api):
    """Resolve best HR email available"""
    # Step 1 — from API result directly
    if hr_email_from_api:
        return hr_email_from_api, "api"
    # Step 2 — Google
    email = google_email(company)
    if email:
        return email, "google"
    # Step 3 — Domain guess
    email, src = domain_email(company)
    return email, src


# ============================================================
#  🚫  DUPLICATE + SKIP PROTECTION
# ============================================================

def load_tracker():
    if not os.path.exists(TRACKER_CSV): return []
    for enc in ['utf-8-sig','cp1252','latin-1','utf-8']:
        try:
            with open(TRACKER_CSV,'r',encoding=enc) as f:
                return list(csv.DictReader(f))
        except: continue
    os.remove(TRACKER_CSV)
    return []

def load_contacted_companies():
    """Companies contacted TODAY — skip them tomorrow"""
    rows    = load_tracker()
    today   = datetime.now().strftime('%Y-%m-%d')
    # All companies ever contacted
    all_cos = {r['company'].lower().strip() for r in rows if r.get('company')}
    # All emails ever sent
    all_emails = {r['hr_email'].lower() for r in rows if r.get('hr_email')}
    return all_cos, all_emails

def load_skipped():
    """Load manually skipped companies"""
    if not os.path.exists(SKIP_FILE): return set()
    with open(SKIP_FILE,'r',encoding='utf-8') as f:
        return {l.strip().lower() for l in f if l.strip()}

def add_skip(company):
    with open(SKIP_FILE,'a',encoding='utf-8') as f:
        f.write(company.lower().strip() + '\n')

def log_entry(platform, company, hr_name, hr_email, role,
              email_source, subject, status):
    exists  = os.path.exists(TRACKER_CSV)
    fu_date = (datetime.now()+timedelta(days=FOLLOWUP_DAYS)).strftime('%Y-%m-%d') \
              if status == "Sent" else ""
    with open(TRACKER_CSV,'a',newline='',encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=TRACKER_FIELDS)
        if not exists: w.writeheader()
        w.writerow({
            'date'         : datetime.now().strftime('%Y-%m-%d %H:%M'),
            'platform'     : platform,
            'company'      : company,
            'hr_name'      : hr_name,
            'hr_email'     : hr_email,
            'role'         : role,
            'email_source' : email_source,
            'subject'      : subject,
            'status'       : status,
            'followup_date': fu_date,
            'followup_sent': 'No',
        })

def check_followups():
    rows  = load_tracker()
    today = datetime.now().strftime('%Y-%m-%d')
    count = 0
    for row in rows:
        if (row.get('followup_date') == today and
            row.get('followup_sent') == 'No' and
            row.get('status') == 'Sent'):
            subj, body = write_followup(row['company'], row['hr_name'], row['role'])
            if send_gmail(row['hr_email'], subj, body, attach=False):
                count += 1
                tg_send(f"🔁 *Follow-up sent!*\n🏢 {row['company']}\n📧 {row['hr_email']}")
                updated = [{**r, 'followup_sent':'Yes'} if r['hr_email']==row['hr_email'] else r for r in rows]
                with open(TRACKER_CSV,'w',newline='',encoding='utf-8-sig') as f:
                    w = csv.DictWriter(f, fieldnames=TRACKER_FIELDS)
                    w.writeheader(); w.writerows(updated)
            time.sleep(3)
    if count:
        tg_send(f"✅ {count} follow-up(s) sent today!")
    else:
        tg_send("ℹ️ Koi follow-up due nahi aaj.")


# ============================================================
#  🤖  GROQ AI
# ============================================================

def call_groq(prompt):
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization":f"Bearer {GROQ_API_KEY}",
                     "Content-Type":"application/json"},
            json={"model":"llama-3.3-70b-versatile",
                  "messages":[{"role":"user","content":prompt}],
                  "max_tokens":1000,"temperature":0.7},
            timeout=30
        )
        d = r.json()
        if "error" in d:
            print(f"[Groq] {d['error']['message']}")
            return None
        return d["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"[Groq] {e}")
        return None

def write_email(company, hr_name, role, platform, job_desc=""):
    greeting = f"Dear {hr_name.split()[0]}" if hr_name not in ["","Hiring Team"] else "Dear Hiring Manager"
    result   = call_groq(
        f"""Write a professional cold outreach job application email.

Greeting : "{greeting}"
Company  : {company}
Role     : {role}
Platform : Found on {platform}
Job info : {job_desc[:200] if job_desc else 'M365/Cloud Infrastructure role'}

Candidate — Junaidi Owais, M365 & Cloud Infrastructure Engineer, IBM (3+ yrs):
• Manages M365 for 500+ enterprise users
• Reduced phishing 40% via SPF/DKIM/DMARC
• Cut admin workload 30% via PowerShell automation
• Expert: Azure AD/Entra ID, Exchange Online, Intune MDM/MAM,
  Conditional Access, MFA, PIM, RBAC, Windows Server, Defender 365

Rules:
- Start with exactly the greeting provided
- Max 130 words total, 3 paragraphs
- Human confident tone, no generic openers
- Reference the specific company and role
- End with full signature

Return ONLY valid JSON:
{{"subject":"...","body":"..."}}""")

    if result:
        try:
            s = result.strip()
            p = json.loads(s[s.find('{'):s.rfind('}')+1])
            if p.get("subject") and p.get("body"):
                return p["subject"], p["body"]
        except: pass
    return fallback_email(company, hr_name, role)

def write_followup(company, hr_name, role):
    greeting = f"Dear {hr_name.split()[0]}" if hr_name not in ["","Hiring Team"] else "Dear Hiring Manager"
    result   = call_groq(
        f"""Write a short polite follow-up email.
Application for {role} at {company} was sent {FOLLOWUP_DAYS} days ago.
Greeting: "{greeting}" | Candidate: Junaidi Owais — M365 Engineer at IBM
Max 80 words. Polite not pushy. Full signature at end.
Return ONLY JSON: {{"subject":"...","body":"..."}}""")
    if result:
        try:
            s = result.strip()
            p = json.loads(s[s.find('{'):s.rfind('}')+1])
            if p.get("subject") and p.get("body"):
                return p["subject"], p["body"]
        except: pass
    greeting = f"Dear {hr_name.split()[0]}" if hr_name not in ["","Hiring Team"] else "Dear Hiring Manager"
    return (
        f"Follow-up: {role} Application — Junaidi Owais",
        f"""{greeting},\n\nI wanted to follow up on my {role} application at {company} sent {FOLLOWUP_DAYS} days ago. I remain very interested in this opportunity.\n\nWould love to connect at your convenience.\n\nBest regards,\nJunaidi Owais\n{CANDIDATE['phone']} | {CANDIDATE['email']}\n{CANDIDATE['linkedin']}"""
    )

def fallback_email(company, hr_name, role):
    greeting = f"Dear {hr_name.split()[0]}" if hr_name not in ["","Hiring Team"] else "Dear Hiring Manager"
    return (
        f"Application – {role} | Junaidi Owais | 3+ Yrs M365 @ IBM",
        f"""{greeting},\n\nI am Junaidi Owais, an M365 & Cloud Infrastructure Engineer with 3+ years at IBM managing Microsoft 365 for 500+ enterprise users. I reduced phishing by 40% via SPF/DKIM/DMARC and cut admin workload 30% via PowerShell automation.\n\nI am very interested in the {role} position at {company}. My expertise in Exchange Online, Azure AD/Entra ID, Intune MDM/MAM, and Conditional Access makes me a strong fit for your team.\n\nPlease find my resume attached. I would love to discuss this opportunity!\n\nBest regards,\nJunaidi Owais\n{CANDIDATE['phone']} | {CANDIDATE['email']}\n{CANDIDATE['linkedin']}"""
    )


# ============================================================
#  📧  GMAIL
# ============================================================

def send_gmail(to_email, subject, body, attach=True):
    try:
        msg            = MIMEMultipart()
        msg['From']    = f"Junaidi Owais <{GMAIL_ADDRESS}>"
        msg['To']      = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        if attach and os.path.exists(RESUME_PATH):
            with open(RESUME_PATH,'rb') as f:
                p = MIMEBase('application','octet-stream')
                p.set_payload(f.read())
                encoders.encode_base64(p)
                p.add_header('Content-Disposition',
                    f'attachment; filename="{os.path.basename(RESUME_PATH)}"')
                msg.attach(p)
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:
            s.login(GMAIL_ADDRESS, GMAIL_APP_PASS)
            s.sendmail(GMAIL_ADDRESS, to_email, msg.as_string())
        return True
    except smtplib.SMTPAuthenticationError:
        print("[Gmail] Auth error!")
        return False
    except smtplib.SMTPRecipientsRefused:
        print(f"[Gmail] Rejected: {to_email}")
        return False
    except Exception as e:
        print(f"[Gmail] {e}")
        return False


# ============================================================
#  📊  EXCEL REPORT
# ============================================================

def generate_excel():
    rows = load_tracker()
    wb   = openpyxl.Workbook()

    # ── Sheet 1: All Applications ──
    ws = wb.active
    ws.title = "All Applications"
    hdr_fill = PatternFill("solid", fgColor="1F4E79")
    hdr_font = Font(bold=True, color="FFFFFF", size=11)
    thin     = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'),  bottom=Side(style='thin')
    )
    headers = ['Date','Platform','Company','HR Name','HR Email',
               'Role','Email Source','Subject','Status',
               'Follow-up Date','Follow-up Sent']
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill      = hdr_fill
        cell.font      = hdr_font
        cell.border    = thin
        cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 20

    green_fill = PatternFill("solid", fgColor="C6EFCE")
    red_fill   = PatternFill("solid", fgColor="FFC7CE")
    for ri, row in enumerate(rows, 2):
        vals = [
            row.get('date',''), row.get('platform',''), row.get('company',''),
            row.get('hr_name',''), row.get('hr_email',''), row.get('role',''),
            row.get('email_source',''), row.get('subject','')[:60], row.get('status',''),
            row.get('followup_date',''), row.get('followup_sent',''),
        ]
        fill = green_fill if row.get('status')=='Sent' else red_fill
        for ci, val in enumerate(vals, 1):
            cell        = ws.cell(row=ri, column=ci, value=val)
            cell.fill   = fill
            cell.border = thin
            cell.alignment = Alignment(vertical='center')

    for col in ws.columns:
        max_len = max((len(str(c.value or '')) for c in col), default=0)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 45)

    # ── Sheet 2: Summary by Platform ──
    ws2 = wb.create_sheet("Platform Summary")
    s_headers = ['Platform','Total','Sent','Failed','Follow-ups Pending']
    for ci, h in enumerate(s_headers, 1):
        cell = ws2.cell(row=1, column=ci, value=h)
        cell.fill   = hdr_fill
        cell.font   = hdr_font
        cell.border = thin
        cell.alignment = Alignment(horizontal='center')

    by_p = {}
    for r in rows:
        p = r.get('platform','Unknown')
        if p not in by_p: by_p[p] = {'total':0,'sent':0,'failed':0,'fu':0}
        by_p[p]['total']  += 1
        by_p[p]['sent']   += r.get('status')=='Sent'
        by_p[p]['failed'] += r.get('status')=='Failed'
        by_p[p]['fu']     += r.get('followup_sent')=='No' and r.get('status')=='Sent'

    for ri, (plat, s) in enumerate(by_p.items(), 2):
        for ci, val in enumerate([plat,s['total'],s['sent'],s['failed'],s['fu']], 1):
            cell = ws2.cell(row=ri, column=ci, value=val)
            cell.border    = thin
            cell.alignment = Alignment(horizontal='center')

    for col in ws2.columns:
        max_len = max((len(str(c.value or '')) for c in col), default=0)
        ws2.column_dimensions[col[0].column_letter].width = min(max_len + 6, 30)

    # ── Sheet 3: Daily Stats ──
    ws3 = wb.create_sheet("Daily Stats")
    d_headers = ['Date','Total Sent','Total Failed']
    for ci, h in enumerate(d_headers, 1):
        cell = ws3.cell(row=1, column=ci, value=h)
        cell.fill   = hdr_fill
        cell.font   = hdr_font
        cell.border = thin
        cell.alignment = Alignment(horizontal='center')

    by_d = {}
    for r in rows:
        d = r.get('date','')[:10]
        if d not in by_d: by_d[d] = {'sent':0,'failed':0}
        by_d[d]['sent']   += r.get('status')=='Sent'
        by_d[d]['failed'] += r.get('status')=='Failed'

    for ri, (date, s) in enumerate(sorted(by_d.items()), 2):
        for ci, val in enumerate([date, s['sent'], s['failed']], 1):
            cell = ws3.cell(row=ri, column=ci, value=val)
            cell.border    = thin
            cell.alignment = Alignment(horizontal='center')

    for col in ws3.columns:
        ws3.column_dimensions[col[0].column_letter].width = 18

    wb.save(EXCEL_FILE)
    print(f"[Excel] Saved: {EXCEL_FILE}")


# ============================================================
#  🚀  MAIN AGENT RUN
# ============================================================

def run_agent():
    global agent_running, stop_flag
    agent_running = True
    sent_count    = 0
    processed     = 0

    try:
        # Check follow-ups first
        tg_send("🔁 *Pehle follow-ups check karte hain...*")
        check_followups()

        # Load already contacted + skipped
        contacted_cos, contacted_emails = load_contacted_companies()
        skipped_cos = load_skipped()
        skip_all    = contacted_cos | skipped_cos

        tg_send(
            f"📋 *Protection Active:*\n"
            f"⏭ Already contacted: {len(contacted_cos)} companies\n"
            f"🚫 Manually skipped: {len(skipped_cos)} companies\n"
            f"✅ All will be skipped automatically!"
        )

        # Fetch jobs via RapidAPI JSearch
        unique_jobs = fetch_all_jobs()

        if not unique_jobs:
            tg_send(
                "❌ *Koi job nahi mila!*\n\n"
                "Possible reasons:\n"
                "• RapidAPI limit exceed ho gayi\n"
                "• JSearch API subscribe karo: rapidapi.com\n"
                "• Internet slow hai\n\n"
                "Thodi der baad /apply karo!"
            )
            agent_running = False
            return

        tg_send(f"✅ *{len(unique_jobs)} unique companies mili hain!*\nEmails bhejne shuru karta hoon...")

        # Filter out already contacted + skipped
        fresh_jobs = []
        for job in unique_jobs:
            co_key = job['company'].lower().strip()
            if co_key in skip_all:
                print(f"[Skip] Already contacted: {job['company']}")
                continue
            fresh_jobs.append(job)

        tg_send(
            f"🆕 *{len(fresh_jobs)} fresh companies* (already contacted wale skip kiye)\n"
            f"📧 Max {DAILY_LIMIT} emails bhejunga aaj"
        )

        # Process each job
        for job in fresh_jobs:
            if stop_flag or processed >= DAILY_LIMIT:
                break

            company  = job['company'].strip()
            title    = job['title'].strip()
            hr_name  = job.get('hr_name', 'Hiring Team')
            hr_email = job.get('hr_email', '').strip()
            platform = job.get('platform', 'Naukri')
            desc     = job.get('desc', '')

            # Resolve email
            hr_email, email_source = resolve_email(company, hr_email)

            # Skip if email already used
            if hr_email.lower() in contacted_emails:
                print(f"[Skip] Email already used: {hr_email}")
                continue

            # Write AI personalized email
            subject, body = write_email(company, hr_name, title, platform, desc)

            # Send via Gmail
            ok     = send_gmail(hr_email, subject, body, attach=True)
            status = "Sent" if ok else "Failed"

            # Log to tracker
            log_entry(platform, company, hr_name, hr_email, title,
                      email_source, subject, status)

            if ok:
                contacted_emails.add(hr_email.lower())
                skip_all.add(company.lower().strip())
                sent_count += 1
                tg_send(
                    f"✅ *Email #{sent_count} Sent!*\n"
                    f"🏢 *{company}*\n"
                    f"👤 HR: {hr_name}\n"
                    f"📧 `{hr_email}`\n"
                    f"💼 {title}\n"
                    f"📌 {platform}\n"
                    f"📎 Resume attached\n"
                    f"🔑 Email source: _{email_source}_"
                )
            else:
                tg_send(f"❌ Failed: *{company}* → `{hr_email}`")

            processed += 1
            if processed < DAILY_LIMIT and not stop_flag:
                time.sleep(5)   # 5s delay between emails

        # Generate Excel report
        generate_excel()

        # Final summary
        tg_send(
            f"🎉 *Agent Run Complete!*\n\n"
            f"✅ Emails sent today: *{sent_count}*\n"
            f"❌ Failed: *{processed - sent_count}*\n"
            f"📊 Excel updated: `{EXCEL_FILE}`\n"
            f"🔁 Follow-ups: {FOLLOWUP_DAYS} din baad automatically\n\n"
            f"⏰ *Kal phir /apply bhejo fresh jobs ke liye!*\n"
            f"_(Aaj ki saari companies automatically skip ho jayengi)_"
        )

    except Exception as e:
        tg_send(f"❌ Agent error: `{str(e)[:150]}`")
        print(f"[Agent] Error: {e}")
        import traceback; traceback.print_exc()

    agent_running = False


# ============================================================
#  🤖  TELEGRAM POLLING LOOP
# ============================================================

def start_bot():
    global last_update
    print("""
╔══════════════════════════════════════════════════════════╗
║    AI Job Agent — Junaidi Owais                          ║
║    RapidAPI JSearch + Groq AI + Gmail + Telegram         ║
╚══════════════════════════════════════════════════════════╝""")

    resume_ok = '✅ Found!' if os.path.exists(RESUME_PATH) else '⚠️ Place PDF in same folder!'
    print(f"[Config] Resume: {resume_ok}")
    print(f"[Config] Tracker: {TRACKER_CSV}")
    print(f"[Config] Excel: {EXCEL_FILE}")
    print("[Bot] Waiting for Telegram commands...")

    tg_send(
        "🟢 *Job Agent Online!*\n\n"
        f"📌 API: RapidAPI JSearch ✅\n"
        f"🤖 AI: Groq Llama 3.3 70B ✅\n"
        f"📧 Gmail: {GMAIL_ADDRESS} ✅\n"
        f"📍 Location: {LOCATION}\n"
        f"📧 Daily limit: {DAILY_LIMIT} emails\n"
        f"Resume: {resume_ok}\n\n"
        "🚀 *Send /apply to start!*\n"
        "Aaj jo companies contact hongi, kal automatically skip ho jayengi! ✅"
    )

    while True:
        try:
            updates = tg_updates(last_update + 1)
            for upd in updates:
                last_update = upd["update_id"]
                msg     = upd.get("message", {})
                text    = msg.get("text", "")
                chat_id = str(msg.get("chat", {}).get("id", ""))
                if chat_id == TELEGRAM_CHAT and text:
                    print(f"[Bot] Got: {text}")
                    tg_handle(text)
        except Exception as e:
            print(f"[Bot] Poll error: {e}")
            time.sleep(5)


if __name__ == "__main__":
    start_bot()
