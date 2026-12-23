# Regression 2026-12-23: the incremental funding refresh asked for data from "last + 8h". Binance
# stamps jitter by a few milliseconds, so an observation stamped slightly early was never downloaded.
import pandas as pd
import requests

from quantsys.data import fetch_funding_rate


class _Reply:
    def __init__(self, rows):
        self.rows = rows

    def raise_for_status(self):
        pass

    def json(self):
        return self.rows


def test_refresh_does_not_skip_an_observation_stamped_early(tmp_path, monkeypatch):
    first = pd.Timestamp("2026-06-01", tz="UTC")
    # 5 ms late, then on time, then late again: exactly 8 h after the first one is past the second
    stamps = [int((first + pd.Timedelta(hours=8 * i)).timestamp() * 1000) + (5 if i % 2 == 0 else 0) for i in range(6)]
    pd.DataFrame({"open_time": pd.to_datetime(stamps[:1], unit="ms", utc=True), "funding_rate": [0.1]}).to_parquet(tmp_path / "funding_rate.parquet")

    def get(url, params=None, timeout=None):
        return _Reply([{"fundingTime": s, "fundingRate": "0.1"} for s in stamps if s >= params["startTime"]])

    monkeypatch.setattr(requests, "get", get)
    monkeypatch.setattr("time.sleep", lambda s: None)
    out = fetch_funding_rate("BTCUSDT", "2026-06-01", str(tmp_path))
    assert list(out["open_time"]) == list(pd.to_datetime(stamps, unit="ms", utc=True))
