# 🦞 OpenClaw — Personal AI Assistant

> Brain: Groq | Ears: Telegram | Path: Railway

---

## Files
- `main.py` — Main OpenClaw bot
- `requirements.txt` — Python dependencies
- `Procfile` — Railway process config
- `.env.example` — Environment variable template

---

## Deployment Steps

### Step 1 — Push to GitHub
1. Create a new GitHub repository (e.g. `openclaw-bot`)
2. Upload all these files to the repo

### Step 2 — Deploy on Railway
1. Go to [railway.app](https://railway.app)
2. Click **New Project** → **Deploy from GitHub**
3. Select your `openclaw-bot` repo
4. Go to **Variables** tab and add:
   - `TELEGRAM_TOKEN` = your telegram bot token
   - `GROQ_API_KEY` = your groq api key
5. Railway will auto-deploy! 🚀

---

## Telegram Commands
| Command | Action |
|---------|--------|
| `/start` | Wake up OpenClaw |
| `/mode` | Check current mode |
| `/clear` | Clear memory |
| `/help` | Show help |

---

## Modes
| Time | Mode | Role |
|------|------|------|
| 5am - 10am | 🌅 Morning Briefing | Secretary |
| 10am - 6pm | ☀️ Working Assistant | IT & Work Help |
| 6pm - 5am | 🌙 Research Mode | Analyst |

---

Made with 💪 for Big Brother Kim — Novotel Sihanoukville Holiday Resort
