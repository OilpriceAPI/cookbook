"""QuantConnect LEAN Custom Data Loader for OilPriceAPI.

Demonstrates how to ingest source-timestamped energy prices (Brent, WTI,
Henry Hub, Waha, Dutch TTF, diesel, etc.) into a QuantConnect LEAN algorithm
via `PythonData`.

Docs: https://docs.oilpriceapi.com
OpenAPI: https://api.oilpriceapi.com/.well-known/openapi.json
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone

try:
    from AlgorithmImports import (  # type: ignore[import-not-found]
        QCAlgorithm,
        PythonData,
        Resolution,
        SubscriptionDataSource,
        SubscriptionTransportMedium,
        FileFormat,
    )
except ImportError:  # Allows syntax checks and local import outside LEAN cloud
    QCAlgorithm = object  # type: ignore[misc,assignment]
    PythonData = object  # type: ignore[misc,assignment]
    Resolution = None  # type: ignore[assignment]
    SubscriptionDataSource = None  # type: ignore[assignment]
    SubscriptionTransportMedium = None  # type: ignore[assignment]
    FileFormat = None  # type: ignore[assignment]


class OilPriceAPIDemoSpot(PythonData):
    """Keyless demo spot/benchmark feed from GET /v1/demo/prices.

    For production backtests and extended history (using `Authorization: Token`
    or `as_of` point-in-time queries), export your series via the OilPriceAPI
    Python SDK (`pip install oilpriceapi`) into ObjectStore or a scheduled CSV.
    """

    COMMODITY_CODE = "WTI_USD"

    def GetSource(self, config, date, isLiveMode):  # noqa: N802
        return SubscriptionDataSource(
            "https://api.oilpriceapi.com/v1/demo/prices?client=quantconnect",
            SubscriptionTransportMedium.Rest,
            FileFormat.UnfoldingCollection,
        )

    def Reader(self, config, line, date, isLiveMode):  # noqa: N802
        if not line or not line.strip():
            return None
        try:
            payload = json.loads(line)
        except ValueError:
            return None

        prices = (payload.get("data") or {}).get("prices") or []
        row = next((p for p in prices if p.get("code") == self.COMMODITY_CODE), None)
        if not row or row.get("price") is None:
            return None

        point = OilPriceAPIDemoSpot()
        point.Symbol = config.Symbol
        ts = row.get("updated_at") or row.get("created_at")
        parsed = (
            datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc).replace(tzinfo=None)
            if isinstance(ts, str)
            else date
        )
        point.Time = parsed
        point.EndTime = parsed + timedelta(hours=1)
        point.Value = float(row["price"])
        point["Code"] = row["code"]
        point["Currency"] = row.get("currency", "USD")
        point["Unit"] = row.get("unit", "barrel")
        return point


class OilPriceAPIExampleAlgorithm(QCAlgorithm):
    """Minimal LEAN algorithm subscribing to OilPriceAPI demo benchmarks."""

    def Initialize(self):  # noqa: N802
        self.SetStartDate(2026, 1, 1)
        self.SetCash(100_000)
        self.wti = self.AddData(OilPriceAPIDemoSpot, "WTI_USD", Resolution.Hour).Symbol
        self.api_key = os.environ.get("OILPRICEAPI_KEY", "")

    def OnData(self, data):  # noqa: N802
        if self.wti in data and data[self.wti] is not None:
            obs = data[self.wti]
            self.Debug(f"{obs.Time} {obs['Code']}={obs.Value} {obs['Currency']}/{obs['Unit']}")
