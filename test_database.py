import tempfile
import unittest
from pathlib import Path

from audit_database import AuditDatabase
from semantic_engine import semantic_schema


class AuditDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = AuditDatabase(Path(self.temp_dir.name) / "test.db")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_transcript_crud_and_deduplication(self):
        transcript_id, created = self.database.create_transcript(
            "atendimento.txt", "Cliente: teste", "Cliente: teste", {"Protocolo": []}
        )
        self.assertTrue(created)
        duplicate_id, duplicate_created = self.database.create_transcript(
            "outro-nome.txt", "Cliente: teste", "Cliente: teste", {}
        )
        self.assertFalse(duplicate_created)
        self.assertEqual(transcript_id, duplicate_id)

        record = self.database.get_transcript(transcript_id)
        self.assertEqual(record["filename"], "atendimento.txt")
        self.assertTrue(self.database.update_transcript(transcript_id, "novo.txt", "revisado", "reviewed"))
        updated = self.database.get_transcript(transcript_id)
        self.assertEqual(updated["filename"], "novo.txt")
        self.assertEqual(updated["status"], "reviewed")
        self.assertTrue(self.database.delete_transcript(transcript_id))
        self.assertIsNone(self.database.get_transcript(transcript_id))

    def test_analysis_crud_and_cascade(self):
        transcript_id, _ = self.database.create_transcript("a.txt", "texto", "texto", {})
        analysis_id = self.database.create_analysis(
            transcript_id, "heuristic", None, "completed", {"score": 80}
        )
        analysis = self.database.get_analysis(analysis_id)
        self.assertEqual(analysis["result"]["score"], 80)
        self.assertEqual(self.database.stats()["analyses"], 1)
        self.database.delete_transcript(transcript_id)
        self.assertIsNone(self.database.get_analysis(analysis_id))

    def test_audit_history_is_recorded(self):
        transcript_id, _ = self.database.create_transcript("a.txt", "texto", "texto", {})
        self.database.update_transcript(transcript_id, "b.txt", "nota", "reviewed")
        actions = [event["action"] for event in self.database.list_events()]
        self.assertIn("created", actions)
        self.assertIn("updated", actions)


class SemanticSchemaTests(unittest.TestCase):
    def test_schema_is_strict_and_has_required_sections(self):
        schema = semantic_schema()
        self.assertFalse(schema["additionalProperties"])
        self.assertIn("criteria", schema["required"])
        self.assertIn("inadherences", schema["required"])
        self.assertIn("root_cause", schema["required"])


if __name__ == "__main__":
    unittest.main()
