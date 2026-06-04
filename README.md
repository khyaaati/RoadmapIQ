# RoadmapIQ – AI-Powered Product Roadmap Prioritization

A decision-support tool that ingests stakeholder feedback, market signals, and OKR targets to generate data-driven feature prioritization recommendations — helping PMs and TPMs cut roadmap planning time and align cross-functional teams faster.

## Overview

RoadmapIQ addresses a core TPM challenge: translating noisy stakeholder inputs and competing business priorities into a clear, defensible feature roadmap. The tool processes structured and unstructured inputs, scores features against OKR alignment and user impact, and outputs prioritized roadmap recommendations with written business justifications.

## Features

- **Stakeholder Input Aggregation** – Collects and normalizes feedback from engineering, design, and business teams
- **OKR Alignment Scoring** – Scores each feature candidate against defined business objectives
- **Market Signal Integration** – Pulls competitor data and industry trends via API to contextualize prioritization
- **Prioritization Engine** – Ranks features using a weighted scoring model (user value, technical feasibility, strategic fit)
- **Recommendation Reports** – Generates written business recommendations with supporting data for each sprint cycle

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| Database | PostgreSQL |
| Data Processing | Pandas, SQL |
| Visualization | Tableau, Power BI |
| APIs | REST APIs for market signal ingestion |

## Product Metrics

- **Roadmap Planning Time** – Reduced by **40%** through automated scoring and recommendation generation
- **Stakeholder Alignment** – Cross-functional agreement rate improved across 3 simulated team environments
- **OKR Coverage** – 95%+ of prioritized features mapped to active business objectives

## Architecture

```
Stakeholder Inputs ──► Input Normalizer ──► Scoring Engine
Market Signals API ──►                          │
OKR Definitions   ──►                          ▼
                                    Feature Priority Rankings
                                          │
                                          ▼
                              Written Business Recommendations
```

## Getting Started

```bash
# Clone the repository
git clone https://github.com/khyaaati/RoadmapIQ.git
cd RoadmapIQ

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Add PostgreSQL URI and API keys to .env

# Run the app
python app.py
```

## Configuration

```env
POSTGRES_URI=postgresql://user:password@localhost:5432/roadmapiq
MARKET_API_KEY=your_api_key
OKR_CONFIG_PATH=config/okrs.json
```

## Status

🔵 Completed – Jan 2025 to Apr 2025

## Author

**Khyati Vora**
[LinkedIn](https://linkedin.com/in/khyati-v-788231235) · [GitHub](https://github.com/khyaaati)
