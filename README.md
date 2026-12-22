# OilPriceAPI Cookbook

Runnable recipes for [OilPriceAPI](https://oilpriceapi.com), a REST API for
oil, natural gas, refined products, marine fuels, futures, and carbon prices.
The base URL is `https://api.oilpriceapi.com` and authentication is a single
header: `Authorization: Token YOUR_KEY`. Every recipe in this repo was
executed against production before it was committed; the outputs shown are
real and dated.

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python recipes/01_first_price_no_key.py   # works with NO key
node js/12_first_price.mjs                           # Node 18+, no npm install
bash curl/13_first_price.sh                          # curl + jq
```

Machine-readable index: [`recipes.json`](recipes.json) · Agent spec:
[llms-full.txt](https://api.oilpriceapi.com/llms-full.txt)

## Using an AI agent? Start here

- **MCP overview & client setup:** [oilpriceapi.com/mcp](https://www.oilpriceapi.com/mcp) —
  full guide for connecting Claude, ChatGPT, Cursor, Windsurf, LangChain, and
  PydanticAI.
- **Zero-install hosted MCP (Streamable HTTP):** Connect Claude, ChatGPT,
  Cursor, LangChain, or PydanticAI directly to `https://mcp.oilpriceapi.com/mcp`
  (keyless demo works without signup).
- **Local stdio MCP:** `npx -y oilpriceapi-mcp --scope read` exposes the broader
  read-only tool surface over the same data — point-in-time history, gas hubs,
  futures curves, spreads, well permits, and alerts.
- **Framework starters:** See [`integrations/agents/`](integrations/agents/) for
  drop-in **LangChain**, **PydanticAI**, **CrewAI**, and **LlamaIndex** examples,
  [`integrations/quantconnect/`](integrations/quantconnect/) for a
  **QuantConnect LEAN** custom data loader, and [`postman/`](postman/) for an
  importable **Postman v2.1 collection**.

## Recipes, grouped by job

**Get a price**

| #   | Recipe                                                                                                            | Key   |
| --- | ----------------------------------------------------------------------------------------------------------------- | ----- |
| 01  | [First price, no key](recipes/01_first_price_no_key.py) — the no-key demo serves 37 codes from the full catalogue | none  |
| 10  | [A production client in 40 lines](recipes/10_resilient_client.py) — error envelope, 429 backoff, quota check      | free+ |
| 09  | [Give an AI agent prices](recipes/09_agent_tool.py) — tool function + OpenAI schema + MCP config                  | free+ |
| 12  | [First price from Node.js](js/12_first_price.mjs) — built-in `fetch`, no dependencies; demo without a key, quota headers with one | none / [free key](https://oilpriceapi.com/auth/signup?utm_source=github_examples&utm_medium=integration&utm_campaign=acq_q4) |
| 13  | [Prices from the shell](curl/13_first_price.sh) — `curl` + `jq`; several codes in one call | none / [free key](https://oilpriceapi.com/auth/signup?utm_source=github_examples&utm_medium=integration&utm_campaign=acq_q4) |

**Trust it**

| #   | Recipe                                                                                                                          | Key  |
| --- | ------------------------------------------------------------------------------------------------------------------------------- | ---- |
| 06  | [Check series quality first](recipes/06_check_series_quality.py) — per-series grades from measured completeness/freshness       | $19+ |
| 02  | [Backtest without lookahead bias](recipes/02_backtest_without_lookahead.py) — `as_of` reconstructs supported raw-window vintages | $19+ |

**Widen it — same key, your second call**

Already pulling one benchmark on a schedule? These are the natural next calls.

| #   | Recipe                                                                                                                                        | Key       |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| 08  | [Whole watchlist in one request](recipes/08_batch_watchlist_dataframe.py) — batch endpoint, pandas, CSV; one call = one request against quota | $19+      |
| 03  | [Gas hub basis](recipes/03_gas_hub_basis.py) — six US hubs vs Henry Hub in one call                                                           | $19+      |
| 04  | [Bunker prices by port](recipes/04_bunker_prices_by_port.py) — Singapore, Rotterdam, Santos; flat codes at $19, port surface at $99           | $19 / $99 |

**Go deeper**

| #   | Recipe                                                                                                           | Key  |
| --- | ---------------------------------------------------------------------------------------------------------------- | ---- |
| 05  | [Deep history to 1997](recipes/05_deep_history_1997.py) — arbitrary ranges via `by_period`                       | $19+ |
| 07  | [Futures curve structure](recipes/07_futures_curve_contango.py) — full Brent curve + contango/backwardation call | $99+ |

**Stop polling**

| #  | Recipe | Key |
| -- | ------ | --- |
| 11 | [Alerts, signed webhooks, and watches](recipes/11_stop_polling_push.py) — verify a real push delivery, print the watch's next run, then clean up every temporary resource | $49+ |
| 14 | [Webhook receiver that verifies signatures](recipes/14_webhook_receiver.py) — HMAC-SHA256 over the raw body and timestamp, replay window, retry de-duplication | $49+ ([sign up](https://oilpriceapi.com/auth/signup?utm_source=github_examples&utm_medium=integration&utm_campaign=acq_q4)) |
| 15 | [Price alert to your webhook](recipes/15_alert_to_webhook.py) — register the endpoint for `alert.triggered`, create the alert, test it | $49+ ([sign up](https://oilpriceapi.com/auth/signup?utm_source=github_examples&utm_medium=integration&utm_campaign=acq_q4)) |

**Run a fleet or aviation desk**

| #  | Recipe | Key |
| -- | ------ | --- |
| 16 | [Weekly fuel surcharge](recipes/16_fuel_surcharge.py) — your schedule against the DOE (EIA) weekly diesel index, `DIESEL_RETAIL_USD` or a region ([diesel surcharge benchmark](https://www.oilpriceapi.com/benchmarks/fuel-surcharge-diesel-api)) | [free key](https://oilpriceapi.com/auth/signup?utm_source=github_examples&utm_medium=integration&utm_campaign=acq_q4) |
| 19 | [Jet fuel charter pricing & Brent crack spread](recipes/19_jet_fuel_aviation.py) — U.S. Gulf Coast Jet-A1 (`JET_FUEL_USD`) and Brent (`BRENT_CRUDE_USD`) charter uplift estimate + crack spread ([jet fuel API benchmark](https://www.oilpriceapi.com/benchmarks/jet-fuel-aviation-api)) | [free key](https://oilpriceapi.com/auth/signup?utm_source=github_examples&utm_medium=integration&utm_campaign=acq_q4) |

**Monitor supply constraints & spreads**

| #  | Recipe | Key |
| -- | ------ | --- |
| 17 | [Energy supply constraints](recipes/17_energy_supply_constraints.py) — list all public-agency constraint monitors (`/v1/constraints/monitors`) and read U.S./PADD indices (`/v1/constraints/us`, `/padd/3`) | free+ / Starter+ beta |
| 18 | [Crack spreads with spot vs. futures basis](recipes/18_crack_spread_benchmark_basis.py) — inspect `benchmark_basis` (`physical_spot` vs. `futures`) on current and historical crack spreads | paid plans |

## Sample output (verified 2026-08-10)

**02 — the point-in-time view.** On 7 Aug 2026 US diesel printed 3.88, then
was revised to 3.90 at 22:10 UTC. The same row, both ways:

```
as-of 2026-08-07 22:00 UTC (what a backtest may see):
  2026-08-07T15:10  $3.88
same rows as known today (revisions applied):
  2026-08-07T15:10  $3.9
```

`as_of` is currently supported only on `/v1/prices/past_day`,
`/v1/prices/past_week`, `/v1/prices/past_month`, and
`/v1/prices/past_year`, with `interval=raw`. Rows observed after the requested
instant are absent. Correction rollback covers revisions recorded from
2026-07-28 forward; it is not a claim of earlier correction-vintage coverage.

**03 — hub basis.** Permian gas under the benchmark, as usual:

```
Henry Hub: $2.80/MMBtu
Waha (West Texas)      1.83   -0.93   since 2025-02-05
Houston Ship Channel   2.23   -0.44   since 2026-07-14
```

**08 — one batch call, six surfaces:**

```
           code  price currency           unit
BRENT_CRUDE_USD  86.17      USD         barrel
VLSFO_BRSSZ_USD 791.50      USD     metric_ton
  EU_CARBON_EUR  83.04      EUR metric_ton_co2
```

## Keys and plans

The Free allowance is **50 requests/day**. Dataset access and limits vary by
plan, source, and account entitlement; check the pricing page before depending
on a paid dataset. Prices as of 2026-08-10; the reviewed source for plan facts is
[product-facts.json](https://api.oilpriceapi.com/product-facts.json) and the
current ladder is at [oilpriceapi.com/pricing](https://oilpriceapi.com/pricing).
The released contract reports `contractVersion` and `reviewedAt`; use the
explicit `freeRequestsWindow` value rather than inferring a window from the
legacy `freeRequestsPerMonth` field name.
[Sign up](https://oilpriceapi.com/auth/signup) ·
[Docs](https://docs.oilpriceapi.com)

## License and data usage

The code in this repository is MIT licensed. **The data the API returns is
not** — it is governed by the
[Data Usage Policy](https://www.oilpriceapi.com/legal/data-usage): standard
plans cover internal workflows; public display or redistribution needs review.
