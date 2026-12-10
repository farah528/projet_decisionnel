from ingestion.generator.generate import event_from_row, generate_events

def test_generator_is_deterministic():
    assert event_from_row(0, 7) == event_from_row(0, 7)

def test_generator_schema_and_labels():
    event = next(generate_events(1, 42))
    assert event["is_synthetic"] is True
    assert event["machine_failure"] in (0, 1)
    assert event["type"] in ("L", "M", "H")

