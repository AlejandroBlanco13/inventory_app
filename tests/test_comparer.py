from core.logic.comparer import InventoryComparer

def sample_items():
    return [
        {"codigo":"111","descripcion":"A","cantidad":2},
        {"codigo":"222","descripcion":"B","cantidad":1},
    ]

def test_scan_and_colors():
    inv = InventoryComparer(sample_items())
    inv.scan("111"); inv.scan("111")  # igual a base
    inv.scan("222"); inv.scan("222")  # mayor que base
    inv.scan("333")                   # no encontrado

    assert inv.get_item("111")["escaneado"] == 2
    assert inv.get_item("222")["escaneado"] == 2
    assert inv.color_for("111") == "verde"
    assert inv.color_for("222") == "amarillo"
    assert inv.not_found["333"] == 1

def test_match_all():
    inv = InventoryComparer(sample_items())
    inv.match_all()
    assert all(inv.color_for(i["codigo"]) == "verde" for i in sample_items())