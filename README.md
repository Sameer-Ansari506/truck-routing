# Weather-Aware Truck Routing

Plan a truck trip and compare up to three routes by the weather the truck will actually drive into. Enter an origin, a destination, a departure time and the load weight. The app finds three truck routes and checks the forecast every 10, 25 or 50 miles at the time the truck reaches each point. It rates each point from Low to No Travel, recommends the safest route (the fastest one when risk is equal), and draws everything on a map with a 0–48 hour corridor forecast slider.

**Live app:** https://truck-routing-three.vercel.app
**API:** https://truck-routing-api-xa87.onrender.com/api/v1/health

The API runs on Render's free plan and sleeps when idle, so the first request can take up to a minute.

![Kansas City to Denver: three routes, checkpoints coloured by risk, and the corridor forecast](docs/screenshot.jpg)

## Run it locally

You need Python 3.12, Node 20.19+ and a free [TomTom API key](https://developer.tomtom.com/) with the Routing and Search APIs. Open-Meteo needs no key.

API (http://localhost:8000):

```bash
cd api
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
cp .env.example .env   # then set TOMTOM_API_KEY
.venv/bin/python manage.py runserver 8000
```

Web (http://localhost:5173):

```bash
cd web
npm install
cp .env.example .env
npm run dev
```

Checks:

```bash
cd api && .venv/bin/ruff check . && .venv/bin/pytest
cd web && npm run typecheck && npm run lint && npm run format:check && npm run build
```

## API

All JSON is camelCase. Every error has the same shape: `{"error": {"code", "message", "fields"?}}`.

| Method | Path | What it does |
|---|---|---|
| GET | `/api/v1/health` | Liveness check |
| GET | `/api/v1/locations?q=denv` | Place search (US, 3+ characters) |
| POST | `/api/v1/trip-plans` | Routes, checkpoints, summaries and the recommendation |
| POST | `/api/v1/corridor-forecasts` | Corridor grid with 49 hours of wind, rain, snow and risk per cell |

Both POST endpoints take `origin`, `destination` (`{label, latitude, longitude}`), `departureTime` (ISO 8601 with offset) and `loadWeightLb`. `trip-plans` also takes `sampleIntervalMiles` (10, 25 or 50).

## Structure

```
api/
  config/        Django settings and URLs
  core/          Shared helpers: geo maths, units, errors, caching, dependency wiring (container.py)
  routing/
    domain/      Pure logic, no I/O: risk rules, sampling and ETAs, recommendation, corridor grid, alternatives
    data/        TomTom and Open-Meteo clients, response parsing, repositories (interfaces + implementations)
    services/    Use cases: find route options, plan a trip, build the corridor forecast
    api/         DRF views, serializers/presenters, error handler
  tests/         Domain, parsing and API tests (fake repositories, no network)
web/src/
  app/           App shell, providers, Zustand UI store
  core/          Config, constants, formatters, small hooks
  data/          Models, API client, repositories, TanStack Query hooks
  ui/components/ Shared UI pieces (button, fields, badge, spinner, ...)
  ui/features/   tripForm, routeList, tripMap (MapLibre layers and hooks), forecastSlider
```

Requests flow one way: view → service → repository → provider client. Domain functions take plain data and return plain data, so most of the logic is tested without Django or the network. `core/container.py` is the only place that chooses the real TomTom and Open-Meteo implementations.

On the web side, server data lives in TanStack Query and UI choices (selected route, checkpoint, slider hour, interval) live in Zustand. The map is created once and lazy-loaded. Updates go through `setData`, paint/layout properties and, for the slider, `setFeatureState`, so moving the slider makes no network request.

## How it works

### Routes

TomTom calculates the route in truck mode with the vehicle weight, the departure time and two alternatives. If fewer than three distinct routes come back, the API asks for detours through via points offset to each side of the main route's midpoint. Routes that overlap another by 90% or more are dropped. If three distinct routes still can't be found, it shows what exists and says so. It never makes up a route.

### Checkpoints and ETAs

Checkpoints sit at the origin, every 10/25/50 miles, and at the destination. A checkpoint's ETA is the departure time plus the travel time to that point. The travel time comes from TomTom's own timings along the route, interpolated by distance. If those timings are missing, it falls back to the checkpoint's share of the route distance.

### Weather

Open-Meteo is asked for hourly wind speed, wind gusts, rain, showers and snowfall in mph and inches, in UTC. Rain, snow and gusts are totals or maximums for the preceding hour, so a truck arriving at 14:20 reads the 15:00 value. Coordinates are rounded to 2 decimals, de-duplicated and sent in batches of 50 in parallel. Results are cached for 15 minutes and routes for 1 hour, so changing the checkpoint interval never asks TomTom again.

### Risk

| Condition | Low | Moderate | High | Severe | No Travel |
|---|---|---|---|---|---|
| Wind (mph) | < 25 | 25–34 | 35–44 | 45–54 | ≥ 55 |
| Rain (in/hr) | < 0.10 | 0.10–0.25 | 0.25–0.50 | 0.50–1.00 | > 1.00 |
| Snow (in/hr) | < 0.5 | 0.5–1.0 | 1.0–2.0 | 2.0–3.0 | > 3.0 |

Load rules: wind 45–54 mph with a load over 30,000 lb is No Travel. Wind 35–44 mph with a load over 40,000 lb is Severe. Wind of 55 mph or more is No Travel for any load.

Each checkpoint covers half the gap to its neighbour on each side, so the miles at each level add up to the route distance. Average risk is weighted by those miles (Low = 0 … No Travel = 4).

### Recommendation

Routes are ranked in this order, comparing miles rounded to 0.1:

1. Fewest No Travel miles
2. Fewest Severe miles
3. Fewest High miles
4. Lowest average risk
5. Shortest travel time

The reason shown on the card names the factor that separated the winner from the runner-up. If every route has No Travel miles, the app says "No safe route for this departure" and labels the best of them as the least bad option.

### Corridor forecast

The corridor is a grid of up to 250 cells covering about 30 miles either side of all routes. All 49 hours (departure to +48 h) are sent in one response. Cells are coloured by risk level, not density, so a cluster of nearby points can't look riskier than it is.

## Assumptions

- Forecast values are decimals, so wind bands are continuous: 34.6 mph is Moderate, 44.9 is High, 54.9 is Severe.
- A value on a shared rain or snow edge goes to the higher level: 0.25 in/hr is High, 0.50 is Severe. The last edge is the exception, because No Travel is written as "greater than": exactly 1.00 in rain and 3.0 in snow are Severe.
- Load limits are strict: exactly 30,000 lb or 40,000 lb does not trigger a load rule.
- A checkpoint's level is the worst of wind, rain and snow after the load rules.
- The rules use sustained wind. Gusts are shown for information only.
- Rain includes Open-Meteo's convective showers.
- A missing forecast value counts as 0.
- Wind speed is read at the same hour as rain and snow (the hour after arrival).
- Place search is limited to the United States.

## Known limits

- ETAs have no driver rest breaks, fuel stops or Hours-of-Service rules, so long trips arrive later in reality and meet different weather.
- Forecasts get less certain further ahead. A trip must finish inside Open-Meteo's 16-day forecast window.
- Open-Meteo's free API is limited per IP address (about 600 locations a minute and 10,000 a day). Render's free plan sends requests from a shared IP, so on busy days other Render users can use up that daily limit. When that happens, the live API answers trip plans with "The weather service is busy right now" until the daily limit resets. Locally, or on a host with its own IP, this does not happen. A paid Open-Meteo key would remove the limit.
- TomTom's free tier allows about 2,500 searches and 20,000 route requests a month. Search is debounced and cached to stay well inside it.
- The cache is in memory in a single worker, so it empties when the free Render instance sleeps or restarts.
- Detour routes depend on the road network near the via points, so sometimes only one or two distinct routes exist.
