# RoadmapIQ

A decision-support tool that ranks product features and explains why each one landed where it did.

Product teams often have to weigh company goals, stakeholder opinions, market demand and effort all at once. RoadmapIQ scores those four inputs, builds a Now / Next / Later plan within team capacity, and shows how much the ranking depends on the weights you chose.

## What it does

- Scores each feature on OKR alignment, stakeholder support, market signal and ease of delivery
- Lowers stakeholder support when teams disagree, and flags the conflict
- Lets you change the weights and capacity and see the new plan
- Tests each ranking by moving every weight up and down 50%
- Writes a plain-language reason for every feature
- Exports the plan as Markdown or CSV

## Run it

```bash
git clone https://github.com/khyaaati/RoadmapIQ.git
cd RoadmapIQ
python -m venv .venv
.venv\Scripts\activate          # macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. It starts with fictional sample data in a local SQLite file.

To use PostgreSQL, copy `.env.example` to `.env` and set `DATABASE_URL`.

## How scoring works

Each component is between 0 and 1. The final score is their weighted average, times 100.

| Component | Default weight | Calculation |
|---|---|---|
| OKR alignment | 40% | Contribution to each objective (0 to 3), weighted by objective importance |
| Stakeholder support | 25% | Average rating (1 to 5), reduced by up to half when teams disagree |
| Market signal | 15% | Average signal strength (1 to 5) |
| Ease of delivery | 20% | Falls as effort grows, reaching 0 at 12 person-weeks |

Features fill Now, then Next, in rank order. A smaller feature can use capacity a larger one can't.

## Structure

```
app.py                  Starts the web app
roadmapiq/scoring.py    Scoring, planning and sensitivity logic
roadmapiq/db.py         Database schema and queries
roadmapiq/web.py        Flask routes
roadmapiq/report.py     Markdown report
sample_data/            Fictional data loaded on first run
tests/                  Scoring and web tests
```

Run the tests with `pip install -r requirements-dev.txt` and `python -m pytest`.

## Limits

- Ratings and market signals are entered by hand. There is no live market data feed.
- It is a local, single-user tool with no login.
- The default weights are a starting point, not a validated model.

## Author

Khyati Vora: [LinkedIn](https://www.linkedin.com/in/khyati-v-788231235/) · [GitHub](https://github.com/khyaaati)
