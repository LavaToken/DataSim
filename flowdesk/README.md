# Flowdesk — Growth Analytics Sandbox

A full-stack growth analytics sandbox for **Flowdesk**, a fictional async-first task management SaaS. The project includes a React landing page, a Python data simulator, and a Streamlit analytics dashboard.

## Project Structure

```
flowdesk/
├── frontend/          # React + Tailwind landing page
├── data/
│   ├── simulate.py    # Generates realistic event data
│   └── events.csv     # 5,000 simulated user events (90 days)
├── dashboard/
│   └── app.py         # Streamlit growth analytics dashboard
├── requirements.txt   # Python dependencies
└── README.md
```

## Quick Start

### 1. Landing Page (Frontend)

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Open the browser console to see tracked events:

- `page_view` — on load
- `cta_click` — hero CTA click
- `pricing_view` — pricing section scrolls into view
- `signup_attempt` — form submission
- `signup_complete` — simulated successful signup

### 2. Data Simulation

```bash
cd flowdesk
pip install -r requirements.txt
python data/simulate.py
```

Generates `data/events.csv` with 5,000 events across a realistic acquisition funnel, including channel-specific conversion rates, device drop-off, multi-session returns, and A/B test variant assignment.

### 3. Analytics Dashboard

```bash
cd flowdesk
streamlit run dashboard/app.py
```

Open [http://localhost:8501](http://localhost:8501) to explore:

1. **Funnel Analysis** — users at each stage, step conversion rates, activation rate
2. **Acquisition Breakdown** — signup volume vs. conversion rate by channel
3. **Retention / Engagement** — 7-day feature usage post-onboarding, day-1/7/30 retention
4. **A/B Test Simulation** — control vs. variant signup page with significance test

## Design System

| Token | Value |
|-------|-------|
| Background | `#0D0D0D` |
| Text | `#F0EDE6` |
| Accent | `#C8872A` (deep amber) |
| Display font | DM Serif Display |
| UI font | IBM Plex Mono |

The landing page and dashboard share this dark, editorial aesthetic.

## Event Funnel

```
page_view → cta_click → signup_attempt → signup_complete
  → onboarding_complete → feature_used → upgraded_to_pro
```

Each simulated user is assigned an acquisition channel, device type, and A/B variant. Conversion probabilities vary by channel quality and device friction.

## Tech Stack

- **Frontend:** React, Vite, Tailwind CSS v4
- **Data:** Python, pandas
- **Dashboard:** Streamlit, Plotly, scipy
