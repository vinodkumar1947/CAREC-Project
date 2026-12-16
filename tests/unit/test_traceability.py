"""Regression checks for issue 59 using isolated, deliberately broken records."""

import pytest

from scripts import validate_traceability as trace


@pytest.mark.parametrize("path, old, new, diagnostic", [
    (trace.TRACE, "250 ms", "500 ms", "REQ-SAFE-001 statement"),
    (trace.REGISTER, "Unexpected motion", "Unrelated", "HAZ-002 name"),
    (trace.TESTS, "test_exact_timeout_boundaries", "renamed", "missing test_exact_timeout_boundaries"),
    (trace.TRACE, "HAZ-003, HAZ-009", "HAZ-007", "REQ-FW-001 hazards"),
    (trace.TRACE, "| HAZ-013 |", "| HAZ-008 |", "REQ-CYB-001 hazards"),
    (trace.TRACE, "| HAZ-012 |", "| HAZ-009 |", "REQ-CYB-002 hazards"),
    (trace.TRACE, "HAZ-002, HAZ-011", "HAZ-012", "REQ-ADP-001 hazards"),
    (trace.TRACE, "Historical", "Implemented", "REQ-FW-001 scope"),
    (trace.TRACE, "REQ-SAFE-002", "REQ-SAFE-001", "duplicate"),
    (trace.TRACE, "REQ-SAFE-003", "REMOVED", "missing or unreviewed"),
    (trace.REGISTER, "HAZ-001", "HAZ-999", "HAZ-001 missing"),
    (trace.TESTS, '"SENSOR_STALE"', '"OTHER"', "lacks parameter SENSOR_STALE"),
    (trace.TESTS, "test_forward_stop_boundary", "renamed", "missing test_forward_stop_boundary"),
    (trace.SCENARIOS, "OBSTACLE_STOP", "OK", "SCN-002"),
    (trace.SCENARIOS, "SCN-002", "SCN-001", "duplicate"),
])
def test_rejects_inconsistent_evidence(monkeypatch, path, old, new, diagnostic):
    read = trace.read

    def changed(root, source):
        text = read(root, source)
        if source == path:
            assert old in text
            return text.replace(old, new, 1)
        return text

    monkeypatch.setattr(trace, "read", changed)
    with pytest.raises(ValueError, match=diagnostic):
        trace.validate(trace.ROOT)


def test_missing_register_reports_canonical_path(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / trace.TRACE).write_bytes((trace.ROOT / trace.TRACE).read_bytes())
    with pytest.raises(ValueError, match=trace.REGISTER):
        trace.validate(tmp_path)
