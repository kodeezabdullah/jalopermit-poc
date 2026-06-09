# AGENT.md

## Project
Vanilla HTML/CSS/JS — no frameworks, no npm, no build tools.

## Stack
- MapLibre GL JS via CDN
- OSRM public API for route geometry
- No dependencies

## Structure
- index.html — entry point
- css/style.css — all styles
- js/permit_data.js — hardcoded Kansas permit data
- js/map.js — MapLibre map + OSRM routing
- js/sidebar.js — permit info panel

## Rules
- Never suggest npm install
- Never add frameworks
- Keep all JS in the js/ folder
- No inline styles — use style.css
