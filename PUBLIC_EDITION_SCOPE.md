# Public Edition Scope

This folder contains the curated public-edition version of the Geopolitical Risk AI Scrambler node that sits around DAO Hub inside the Sampo AI OS ecosystem.

This node is published separately because it provides the geopolitical and supply-chain intelligence layer behind DAO Hub's market, map, and route-risk surfaces: active event tracking, country risk scoring, route disruption visibility, and hypothetical impact simulation.

The original blueprint for this node described a broader product direction than the private source snapshot now preserves. The public edition should therefore be understood as a focused backend slice of that larger concept, not as a claim that every originally envisioned subsystem is present in this repository.

## Included

This public edition intentionally includes:

- a working FastAPI backend for events, country risk scores, news, route impacts, and risk simulation
- seeded geopolitical events, country choropleth data, news headlines, and route disruption examples for fast local evaluation
- Docker runtime files and local development setup
- a lightweight automated test suite for the public API surface
- documentation that explains the node's role relative to DAO Hub
- explicit framing that distinguishes the current public backend slice from the broader original blueprint

## Intentionally Excluded

This repository does not include:

- the broken `core/security.py` fragment from the original private snapshot
- unfinished blueprint-level features that are not coherently implemented in the surviving private source
- wider private orchestration or unpublished ecosystem internals
- raw planning, sales, or strategy material
- any private monitoring or ingestion layers unnecessary for evaluating the public risk-intelligence surface

## Narrative Role

In public ecosystem terms:

- DAO Hub remains the orchestration center
- this repository is one geopolitical intelligence and supply-chain risk node around that center
- both were developed within Sampo AI OS

## Safety And Operational Notes

The public edition removes hard-coded deployment secrets and uses environment-based configuration.

Seeded events, route impacts, and risk scores are illustrative demo datasets for portfolio review, not live intelligence feeds or operational warnings.
