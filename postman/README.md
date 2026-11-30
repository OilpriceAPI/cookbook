# OilPriceAPI Postman Collection

Import [`OilPriceAPI.postman_collection.json`](OilPriceAPI.postman_collection.json)
and [`OilPriceAPI.postman_environment.json`](OilPriceAPI.postman_environment.json)
directly into Postman (or publish to a Postman Public Workspace).

## Quick start
1. Import both files in Postman (**Import → Files**).
2. Run **Public Commodity Catalog** in **1. Keyless Demo** without credentials. The demo prices request has a daily limit. If it returns HTTP 429, wait for the `retry_after` period in the response.
3. To query authenticated endpoints (Energy Supply Constraints, Crack & Basis
   Spreads, Futures Curves, Well Permits, Marine Fuels), select the
   **OilPriceAPI Production** environment and paste your key from
   <https://www.oilpriceapi.com/auth/signup> into `api_key`. Access depends on your plan. A 403 with `CONSTRAINTS_BETA_PLAN_REQUIRED` means the key lacks access to that beta request.

Full OpenAPI specification: <https://api.oilpriceapi.com/.well-known/openapi.json>
