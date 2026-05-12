# Systemize — Family Operating System

A mobile-first dashboard for tracking household finances, debt payoff, insurance policies, and life admin. Built for Gid & Courtney.

## Features

- **Debt Dashboard** — All debts with APRs, balances, 0% rate expiry tracking
- **Avalanche Payoff Strategy** — Priority-ranked debt elimination plan
- **Insurance Register** — Health, dental, life, pet, car, home policies
- **Life Admin Calendar** — School applications, pet care schedule, car MOT/service
- **Web Dashboard** — Swipeable mobile UI with Overview / Debt / Life tabs
- **Telegram Bot** — 11 commands (/status, /debt, /earnings, /bills, /insurance, /claim, /remind, /groceries, /loki, /help)
- **Automated Check-ins** — Weekly Loki care + Monthly debt/credit card sweeps

## Tech Stack

- Static HTML/CSS/JS dashboard (mobile-first, dark theme)
- Python backend: debt engine, Google Sheets integration, Telegram bot
- Google Sheets API for live data sync
- Vercel for hosting

## Local Development

```bash
npx serve .
```

Open http://localhost:3000
