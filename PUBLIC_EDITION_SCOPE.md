# Public Edition Scope

This folder contains the public-edition version of the Geopolitical Risk AI Scrambler node that sits around DAO Hub inside the Sampo AI OS ecosystem.

This node is published separately because it provides the geopolitical and supply-chain intelligence layer behind DAO Hub's market, map, and route-risk surfaces: active event tracking, country risk scoring, route disruption visibility, and hypothetical impact simulation.

## Included

This public edition intentionally includes:

- a working FastAPI backend for events, country risk scores, news, route impacts, and risk simulation
- seeded geopolitical events, country choropleth data, news headlines, and route disruption examples for fast local evaluation
- Docker runtime files and local development setup
- a lightweight automated test suite for the public API surface
- documentation that explains the node's role relative to DAO Hub

## Intentionally Excluded

This repository does not include:

- private internal implementation layers not required for portfolio evaluation
- live external ingestion infrastructure and feed connectors
- wider private orchestration or unpublished ecosystem internals
- raw planning, sales, or strategy material
- non-public monitoring or ingestion layers unnecessary for evaluating the public risk-intelligence surface

## Narrative Role

In public ecosystem terms:

- DAO Hub remains the orchestration center
- this repository is one geopolitical intelligence and supply-chain risk node around that center
- both were developed within Sampo AI OS

## Safety And Operational Notes

The public edition removes hard-coded deployment secrets and uses environment-based configuration.

Seeded events, route impacts, and risk scores are illustrative demo datasets for portfolio review, not live intelligence feeds or operational warnings.
