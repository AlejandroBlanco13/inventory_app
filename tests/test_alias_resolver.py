from typing import Literal
import pytest
from ..core.data.validator import normalizar_codigo

@pytest.mark.parametrize("raw,expected", [
    ("22222200059304.0", "22222200059304"),
    (" 00012345 ", "12345"),
    ("2.22222e+13", "22222200000000"),  # ajusta al esperado real de tu función
    ("ABC-001", "ABC001"),
    ("\n44444\t", "44444"),
])
def test_normalize_code(raw: Literal['22222200059304.0'] | Literal[' 00012345 '] | Literal['2.22222e+13'] | Literal['ABC-001'] | Literal['\n44444\t'], expected: Literal['22222200059304'] | Literal['12345'] | Literal['22222200000000'] | Literal['ABC001'] | Literal['44444']):
    assert normalizar_codigo(raw) == expected