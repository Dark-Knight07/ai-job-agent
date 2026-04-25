# 🔑 API Setup Guide

## 1. RapidAPI JSearch (Job Data)

### Get API Key
1. Go to → https://rapidapi.com
2. Sign up with Google (free)
3. Top right → "My Apps" → "Add New App"
4. Security tab → Copy **API Key**

### Subscribe to JSearch (Free)
1. Go to → https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
2. Click **"Subscribe to Test"**
3. Select **Basic Plan (Free)** — 10 requests/month
4. Click **Subscribe**

### Free Tier Limits
- 10 requests/month on Basic (free)
- Upgrade to Pro for more requests

---

## 2. Groq AI (Email Writing)

### Get API Key (Completely Free)
1. Go to → https://console.groq.com
2. Sign up with Google
3. Left sidebar → "API Keys"
4. Click "Create API Key"
5. Copy key starting with `gsk_...`

### Free Tier Limits
- Unlimited requests (rate limited per minute)
- Llama 3.3 70B model available
- No credit card needed

---

## 3. Telegram Bot

### Create Bot & Get Token
1. Open Telegram → Search `@BotFather`
2. Send `/newbot`
3. Give bot name: `Owais Job Agent`
4. Give username: `owais_job_agent_bot`
5. Copy the **bot token**: `123456:ABC-DEF...`

### Get Your Chat ID
1. Open Telegram → Search `@userinfobot`
2. Send `/start`
3. Copy your **ID number** (e.g., `907240063`)

---

## 4. Gmail App Password

### Enable 2-Step Verification
1. Go to → https://myaccount.google.com
2. Security → 2-Step Verification → Enable

### Create App Password
1. Go to → https://myaccount.google.com/apppasswords
2. Select app: **Mail**
3. Select device: **Windows Computer**
4. Click **Generate**
5. Copy the **16-digit password**: `xxxx xxxx xxxx xxxx`

---

## 5. Configuration in job_agent.py

```python
# Fill all these values before running

RAPIDAPI_KEY   = "your_rapidapi_key_here"
GROQ_API_KEY   = "gsk_your_groq_key_here"
TELEGRAM_TOKEN = "your_bot_token_here"
TELEGRAM_CHAT  = "your_chat_id_here"
GMAIL_ADDRESS  = "your@gmail.com"
GMAIL_APP_PASS = "xxxx xxxx xxxx xxxx"
```

---

## ✅ Setup Checklist

- [ ] RapidAPI account created
- [ ] JSearch API subscribed (free plan)
- [ ] Groq account + API key
- [ ] Telegram bot created + token saved
- [ ] Chat ID noted
- [ ] Gmail 2FA enabled
- [ ] Gmail App Password generated
- [ ] Resume PDF placed in project folder
- [ ] All keys filled in job_agent.py
- [ ] Dependencies installed: `pip install -r requirements.txt`
