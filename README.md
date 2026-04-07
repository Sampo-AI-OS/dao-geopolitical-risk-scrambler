# DAO Geopolitical Risk Scrambler

DAO Geopolitical Risk Scrambler is a curated public-edition node from the Sampo AI OS ecosystem. It provides the geopolitical and supply-chain intelligence layer behind DAO Hub's map, event, and disruption surfaces: active events, country risk scoring, route disruption data, and hypothetical impact simulation.

This repository should be read as a standalone node around DAO Hub, not as the hub itself. DAO Hub remains the orchestration center. This node demonstrates how geopolitical intelligence can be exposed as an operational subsystem within the broader ecosystem.

See `PUBLIC_EDITION_SCOPE.md` for what is included here and what was intentionally left out.

The original product blueprint for this node described a broader system shape than the surviving private snapshot now shows: event-driven ingestion, portfolio-risk relationships, richer frontend analytics, and more advanced intelligence services. This public edition is therefore positioned deliberately as a strong backend-focused slice of that broader concept, centered on the parts that remain technically coherent and portfolio-safe.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-service-009688)
![Docker](https://img.shields.io/badge/Docker-ready-blue)

## Dashboard Preview

![DAO Geopolitical Risk Scrambler risk map](media/Screenshot%202026-04-07%20172006.png)

The first preview shows the map-oriented geopolitical risk view with country risk coloration, active event markers, and disrupted route overlays.

![DAO Geopolitical Risk Scrambler event list](media/Screenshot%202026-04-07%20172220.png)

The second preview shows the event feed with severity, sector exposure, and price-impact summaries across active geopolitical disruptions.

## What This Node Does

The public edition exposes five core capability groups:

1. Event tracking
   Track active geopolitical events by severity, region, sector exposure, and price impact.

2. Country risk scoring
   Return country-level risk scores suitable for map and dashboard layers.

3. News intelligence
   Expose a seeded risk-tagged news feed for geopolitical monitoring views.

4. Supply-chain route analysis
   Surface route disruptions, rerouting suggestions, delay estimates, and cost impacts.

5. Scenario simulation
   Simulate expected market and supply-chain impact for hypothetical geopolitical events.

## Capability Summary

- authenticated analyst workflow
- seeded local admin for quick evaluation
- active event feed and country risk map data
- route disruption and rerouting views
- scenario simulation endpoint for new event assumptions
- Docker and local dev workflow suitable for portfolio review

## Data Source Mode

The default public edition runs in `seeded_demo` mode.

- `demo_seeded_data.py` contains the portfolio-safe demonstration dataset
- `event_scrapers.py` is the future interface point for live collection or ingestion adapters
- `/health` exposes the current `data_mode`, so the runtime clearly signals whether it is serving demo data or a future live mode

That means the demo dataset no longer needs to live inline in `main.py`, and the path to a future live-data upgrade is structurally clearer.

## Architecture Overview

The public edition keeps the original backend-focused structure while removing broken private fragments and hard-coded deployment assumptions.

- `main.py` exposes the API surface and startup seeding
- `database.py` manages the SQLAlchemy engine and sessions
- `core/models.py` defines ORM models
- `tests/test_api.py` validates the public API surface against the local runtime

## Blueprint Alignment

The broader blueprint direction behind this node included ideas beyond the current curated code surface:

- event-driven geopolitical ingestion and stream processing
- richer portfolio and risk-association layers
- more advanced analytics and frontend dashboard views
- expanded intelligence services beyond the currently preserved backend endpoints

For the public portfolio release, this repository focuses on the strongest surviving and reviewable slice:

- geopolitical event tracking
- country risk scoring
- news and route-disruption visibility
- scenario simulation

That keeps the repository technically credible without overstating private or partially preserved blueprint material as if it were fully implemented here.

## Quick Start

### Docker

```bash
docker compose up --build
```

By default, the service is published on `http://localhost:18010`.

Swagger UI:

```text
http://localhost:18010/docs
```

Health check:

```text
http://localhost:18010/health
```

### Local Development

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 18010
pytest -q
```

## Authentication

The API uses Bearer tokens for protected analyst endpoints.

Seeded local credentials:

- username: `admin`
- password: `changeme`

## Main Endpoints

Public endpoints:

- `GET /health`
- `GET /api/v1/events`
- `GET /api/v1/events/active`
- `GET /api/v1/events/{event_id}`
- `GET /api/v1/risk/countries`
- `GET /api/v1/risk/summary`
- `GET /api/v1/news`
- `GET /api/v1/supply-chain/routes`
- `POST /api/v1/risk/analyze`
- `POST /api/v1/auth/token`

## Relationship To DAO Hub

This repository is the first local staging target in the approved Wave 3 layer around DAO Hub.

Public narrative:

- DAO Hub is the ecosystem center
- DAO Geopolitical Risk Scrambler is a specialized geopolitical and route-risk node
- both were developed within Sampo AI OS
