# Regression (2026-12-22): FRED dates a value at the start of its period, not at its release.
import numpy as np
import pandas as pd
import requests

from quantsys import macro as M


def test_value_is_usable_the_day_after_its_first_release():
    s = pd.Series([1.0, 2.0], index=pd.to_datetime(["2024-01-01", "2024-02-01"]))
    first = pd.DataFrame({"value": [0.9, 1.9], "released": pd.to_datetime(["2024-02-13", "2024-03-12"])}, index=s.index)
    a = M.as_available(s, "cpi_yoy", "M", first)
    assert a.index.tolist() == [pd.Timestamp("2024-02-14"), pd.Timestamp("2024-03-13")] and a.tolist() == [1.0, 2.0]
    assert M.as_available(s, "unemployment", "M", first).tolist() == [0.9, 1.9]


def test_without_vintages_the_delay_starts_at_the_end_of_the_period():
    q = pd.Series([2.9], index=pd.to_datetime(["2025-04-01"]))
    assert M.as_available(q, "gdpnow", "Q").index[0] == pd.Timestamp("2025-08-01")
    m = pd.Series([4.4], index=pd.to_datetime(["2025-02-01"]))
    assert M.as_available(m, "treasury_10y", "M").index[0] == pd.Timestamp("2025-03-04")
    # a vintage archive that starts years later says nothing about the release date
    late = pd.DataFrame({"value": [4.0], "released": pd.to_datetime(["2030-01-01"])}, index=m.index)
    assert M.as_available(m, "treasury_10y", "M", late).index[0] == pd.Timestamp("2025-03-04")


def test_two_periods_released_together_leave_the_later_one():
    s = pd.Series([1.0, 2.0, 3.0], index=pd.to_datetime(["2025-09-01", "2025-10-01", "2025-11-01"]))
    first = pd.DataFrame({"value": s.values, "released": pd.to_datetime(["2025-11-20", "2025-12-16", "2025-12-16"])}, index=s.index)
    a = M.as_available(s, "nfp_level", "M", first)
    assert a.index.is_unique and a.loc["2025-12-17"] == 3.0


def test_every_series_has_a_delay_and_no_period_is_visible_before_it_ends():
    for name, (_, _, freq) in M.FRED_SERIES.items():
        d = pd.date_range("2020-01-01", periods=8, freq={"D": "B", "W": "W-SAT", "M": "MS", "Q": "QS"}[freq])
        a = M.as_available(pd.Series(np.arange(8.0), index=d), name, freq)
        assert (a.index > M.period_end(d, freq)).all(), name


def test_request_errors_never_log_the_key(monkeypatch, caplog):
    def boom(url, params, timeout):
        r = requests.Response()
        r.status_code, r.url = 400, f"{url}?api_key={params['api_key']}"
        return r
    monkeypatch.setattr(M.requests, "get", boom)
    monkeypatch.setattr(M.time, "sleep", lambda s: None)
    assert M.FREDDownloader("not-a-real-key").fetch("X").empty
    monkeypatch.setattr(M.requests, "get", lambda *a, **k: (_ for _ in ()).throw(requests.ConnectionError("api_key=not-a-real-key")))
    assert M.FREDDownloader("not-a-real-key").fetch("X", first_release=True) is None
    assert "not-a-real-key" not in caplog.text and caplog.text


# Expected dates copied from ALFRED, not from the rule: DFII10 of Thu 2026-08-06 came out on Fri 08-07,
# of Fri 2026-09-04 on Tue 09-08 because Monday was Labor Day. Usable from the day after.
def test_series_printed_on_the_next_business_day():
    s = pd.Series([1.0, 2.0], index=pd.to_datetime(["2026-08-06", "2026-09-04"]))
    late = M.as_available(s, "real_rate_10y", "D")
    assert list(late.index) == list(pd.to_datetime(["2026-08-08", "2026-09-09"]))
    assert list(M.as_available(s, "yield_curve_2_10", "D").index) == list(pd.to_datetime(["2026-08-07", "2026-09-05"]))
