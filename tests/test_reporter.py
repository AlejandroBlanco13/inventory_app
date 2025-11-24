from core.logic.reporter import export_manifest
from openpyxl import load_workbook

def test_export_manifest_sections(tmp_path):
    items = [
        {"codigo":"111","descripcion":"A","cantidad":2,"escaneado":1},
        {"codigo":"222","descripcion":"B","cantidad":1,"escaneado":3},
    ]
    out = tmp_path / "salida.xlsx"
    export_manifest(items, not_found={}, path=str(out))
    wb = load_workbook(out)
    names = [s.title for s in wb.worksheets]
    assert any("SOBRANTES" in n.upper() for n in names) or any("FALTANTES" in n.upper() for n in names)