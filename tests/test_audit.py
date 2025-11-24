import logging
from system.audit import get_logger

def test_logger_writes(caplog):
    logger = get_logger("tests")
    with caplog.at_level(logging.INFO):
        logger.info("Evento de prueba")
    assert any("Evento de prueba" in r.message for r in caplog.records)