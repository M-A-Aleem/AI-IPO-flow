# IPO Monitor Automation

A Python automation that monitors U.S. stock market IPOs daily at **9:00 AM Dubai time** and sends email alerts for IPOs with offer amounts exceeding **$200 million USD**.

---

## Requirements

| Requirement | Description |
|-------------|-------------|
| **Python** | 3.10+ |
| **Finnhub API Key** | Free at [finnhub.io](https://finnhub.io) |
| **Gmail App Password** | [Generate here](https://myaccount.google.com/apppasswords) (requires 2FA) |

---

## Task Conditions

✅ Runs daily at **9:00 AM Dubai time**  
✅ Monitors **today's IPOs only** (not future dates)  
✅ Filters IPOs with offer amount **> $200 million USD**  
✅ Sends email with qualifying ticker names  

**Offer Amount Calculation:**
```
Offer Amount = Number of Shares × Price Range Low (conservative estimate)
```

---

## Setup Instructions

### 1. Clone and Install

```bash
git clone https://github.com/M-A-Aleem/AI-Workflow.git
cd AI-Workflow
pip install -r requirements.txt
```

### 2. Configure Credentials

```bash
copy .env.example .env
```

Edit `.env` with your credentials:
```env
FINNHUB_API_KEY=your_finnhub_api_key
GMAIL_ADDRESS=your_email@gmail.com
GMAIL_APP_PASSWORD=your_16_char_app_password
RECIPIENT_EMAIL=your_email@gmail.com
```

### 3. Test the Setup

```bash
# Test email configuration
python -m ipo_monitor.main --test-email

# Test with mock IPO data
python -m ipo_monitor.main --test

# Dry run (fetch real data, no email)
python -m ipo_monitor.main --dry-run
```

### 4. Run Production

```bash
python -m ipo_monitor.main
```

---

## Schedule with Windows Task Scheduler

| Setting | Value |
|---------|-------|
| **Trigger** | Daily at **10:30 AM IST** (= 9:00 AM Dubai = 5:00 AM UTC) |
| **Action** | Start Program |
| **Program** | `run_ipo_monitor.bat` |
| **Start in** | `C:\path\to\AI-Workflow` |

---

## Project Structure

```
AI-Workflow/
├── ipo_monitor/
│   ├── config.py          # Configuration
│   ├── ipo_fetcher.py     # Finnhub API integration
│   ├── email_sender.py    # Gmail SMTP
│   └── main.py            # Entry point
├── .env                   # Credentials (gitignored)
├── .env.example           # Template
├── requirements.txt
├── run_ipo_monitor.bat    # Windows scheduler script
└── README.md
```

---

## CLI Commands

| Command | Description |
|---------|-------------|
| `python -m ipo_monitor.main` | Production run |
| `python -m ipo_monitor.main --test` | Test with mock data |
| `python -m ipo_monitor.main --dry-run` | Fetch data without email |
| `python -m ipo_monitor.main --test-email` | Send test email only |

---

## Data Source

IPO calendar data from [Finnhub.io](https://finnhub.io) free API.

---

## Demo Results

Successfully tested with **3 consecutive runs** sending IPO alerts for:
- **QADRU** (QDRO Acquisition Corp.) - **$230,000,000**

All emails delivered to configured recipient.
