# 01_download_data and 01_update_data both write the production npz, so they must
# configure FeatureBuilder identically. target_type was missing from the update path:
# a full update would have replaced the log-RV dataset with a directional one.
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _builder_kwargs(script):
    tree = ast.parse((ROOT / "scripts" / script).read_text(encoding="utf-8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "FeatureBuilder"]
    assert len(calls) == 1
    return {k.arg for k in calls[0].keywords}


def test_update_and_download_configure_the_builder_with_the_same_arguments():
    a, b = _builder_kwargs("01_download_data.py"), _builder_kwargs("01_update_data.py")
    assert a == b and "target_type" in a
