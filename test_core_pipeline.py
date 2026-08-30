"""Testes do núcleo sem carregar a interface Streamlit.

O aplicativo ainda é um arquivo único. Este carregador seleciona somente imports,
classes, constantes e funções declarados antes dos exemplos pedagógicos.
"""

import ast
import pathlib
import unittest


APP_PATH = pathlib.Path(__file__).with_name("app_auditoria_daycoval.py")


def load_core_namespace():
    tree = ast.parse(APP_PATH.read_text(encoding="utf-8"))
    allowed_nodes = []
    for node in tree.body:
        if getattr(node, "lineno", 0) >= 447:
            continue
        if isinstance(node, ast.Import):
            names = [alias for alias in node.names if alias.name not in {"streamlit", "pandas"}]
            if names:
                allowed_nodes.append(ast.Import(names=names))
        elif isinstance(node, ast.ImportFrom):
            allowed_nodes.append(node)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.FunctionDef, ast.ClassDef)):
            allowed_nodes.append(node)
    module = ast.Module(body=allowed_nodes, type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {"__name__": "audit_core_test", "__file__": str(APP_PATH)}
    exec(compile(module, str(APP_PATH), "exec"), namespace)
    return namespace


class CorePipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = load_core_namespace()

    def test_masks_personal_data(self):
        text = "CPF 123.456.789-00, telefone 11 99999-1234, email ana@example.com"
        masked = self.core["mask_sensitive_text"](text)
        self.assertNotIn("123.456.789-00", masked)
        self.assertNotIn("99999-1234", masked)
        self.assertNotIn("ana@example.com", masked)
        self.assertIn("***.***.***-00", masked)

    def test_recognizes_speaker_variations(self):
        text = "Atendente: Bom dia\n#Cliente: Preciso de ajuda\nOperadora: Vou verificar"
        turns, unassigned = self.core["parse_transcript"](text)
        self.assertEqual([turn.speaker for turn in turns], ["atendente", "cliente", "atendente"])
        self.assertEqual(unassigned, [])

    def test_extracts_traceable_candidate_evidence(self):
        text = "#Cliente: Eu já expliquei isso várias vezes e vou procurar a ouvidoria."
        evidence = self.core["extract_semantic_evidence"](text)
        themes = {item.theme for item in evidence}
        self.assertIn("repeticao", themes)
        self.assertIn("ouvidoria", themes)
        self.assertTrue(all(item.line_number == 1 for item in evidence))

    def test_dynamic_upload_does_not_invent_score(self):
        text = "#Atendente: Bom dia\n#Cliente: Eu não consigo acessar e já expliquei várias vezes."
        result = self.core["build_dynamic_audit"](text, "teste.txt")
        self.assertEqual(result["score_op"], "Não calculado")
        self.assertEqual(result["class_op"], "Revisão necessária")
        self.assertEqual(len(result["detalhe_mon"]), 25)
        self.assertEqual(len(result["inadherences"]), 7)

    def test_score_requires_complete_official_classifications(self):
        criteria = [{"Peso": 5, "Resultado": "Revisão necessária"}]
        self.assertIsNone(self.core["calculate_score"](criteria, []))
        criteria = [{"Peso": 5, "Resultado": "Sim"}, {"Peso": 5, "Resultado": "Parcial"}]
        self.assertEqual(self.core["calculate_score"](criteria, []), 7.5)


if __name__ == "__main__":
    unittest.main()
