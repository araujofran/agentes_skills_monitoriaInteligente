"""Testes do contrato estruturado do motor semântico."""

from semantic_engine import semantic_schema


def test_schema_requires_specialist_council_and_storyteller():
    schema = semantic_schema()
    required = set(schema["required"])
    assert {"specialists", "timeline", "storyteller"} <= required
    specialist_required = set(schema["properties"]["specialists"]["required"])
    assert specialist_required == {
        "quality_auditor",
        "cx_analyst",
        "root_cause_specialist",
        "risk_compliance_monitor",
        "training_coach",
    }


def test_schema_remains_closed_to_unexpected_fields():
    schema = semantic_schema()
    assert schema["additionalProperties"] is False
    assert schema["properties"]["specialists"]["additionalProperties"] is False
    assert schema["properties"]["storyteller"]["additionalProperties"] is False
