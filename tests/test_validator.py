import pandas as pd
from core.data.validator import validate_manifest_columns

def test_ok_columns():
    df = pd.DataFrame({"Artículo": ["1"], "Descripción artículo": ["X"], "Cantidad": [2]})
    ok, missing, mapping = validate_manifest_columns(df.columns)
    assert ok and missing == []
    assert mapping["code"].startswith("Artículo")

def test_missing_columns():
    df = pd.DataFrame({"Articulo": ["1"], "Cantidad": [2]})
    ok, missing, _ = validate_manifest_columns(df.columns)
    assert not ok
    assert "Descripción artículo" in missing