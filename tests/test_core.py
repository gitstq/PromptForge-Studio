"""Tests for PromptForge Studio core modules."""

import json
import os
import sys
import tempfile
import unittest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))

from promptforge.__main__ import Database, PromptScorer, PromptDiff, BUILTIN_TEMPLATES


class TestDatabase(unittest.TestCase):
    """Test database CRUD operations."""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix=".db")
        self.db = Database(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_create_prompt(self):
        p = self.db.create_prompt("Test Prompt", "Hello {{name}}", category="general",
                                  tags=["test"], description="A test prompt")
        self.assertIsNotNone(p)
        self.assertEqual(p["name"], "Test Prompt")
        self.assertEqual(p["version"], 1)
        self.assertEqual(p["category"], "general")

    def test_get_prompt(self):
        created = self.db.create_prompt("Get Test", "Content here")
        fetched = self.db.get_prompt(created["id"])
        self.assertEqual(fetched["id"], created["id"])
        self.assertEqual(fetched["name"], "Get Test")

    def test_get_nonexistent_prompt(self):
        result = self.db.get_prompt("nonexistent")
        self.assertIsNone(result)

    def test_list_prompts(self):
        self.db.create_prompt("Prompt 1", "Content 1", category="dev")
        self.db.create_prompt("Prompt 2", "Content 2", category="general")
        self.db.create_prompt("Prompt 3", "Content 3", category="dev")

        all_prompts = self.db.list_prompts()
        self.assertEqual(len(all_prompts), 3)

        dev_prompts = self.db.list_prompts(category="dev")
        self.assertEqual(len(dev_prompts), 2)

    def test_search_prompts(self):
        self.db.create_prompt("Python Helper", "Help with Python code")
        self.db.create_prompt("JavaScript Tips", "JS tips and tricks")

        results = self.db.list_prompts(search="Python")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "Python Helper")

    def test_update_prompt(self):
        created = self.db.create_prompt("Original", "Original content")
        updated = self.db.update_prompt(created["id"], name="Updated Name",
                                        content="New content", change_note="Changed name")
        self.assertEqual(updated["name"], "Updated Name")
        self.assertEqual(updated["content"], "New content")
        self.assertEqual(updated["version"], 2)

    def test_update_creates_version(self):
        created = self.db.create_prompt("Versioned", "V1 content")
        self.db.update_prompt(created["id"], content="V2 content")
        versions = self.db.get_prompt_versions(created["id"])
        self.assertEqual(len(versions), 2)
        self.assertEqual(versions[0]["version"], 2)
        self.assertEqual(versions[1]["version"], 1)

    def test_delete_prompt(self):
        created = self.db.create_prompt("Delete Me", "Content")
        result = self.db.delete_prompt(created["id"])
        self.assertTrue(result)
        self.assertIsNone(self.db.get_prompt(created["id"]))

    def test_duplicate_prompt(self):
        original = self.db.create_prompt("Original", "Content", category="dev",
                                          tags=["tag1"])
        dup = self.db.duplicate_prompt(original["id"])
        self.assertIsNotNone(dup)
        self.assertEqual(dup["name"], "Original (Copy)")
        self.assertEqual(dup["content"], "Content")
        self.assertNotEqual(dup["id"], original["id"])

    def test_builtin_templates(self):
        self.db.init_builtin_templates()
        templates = self.db.list_prompts(is_template=True)
        self.assertGreater(len(templates), 0)
        names = [t["name"] for t in templates]
        self.assertIn("Code Review Assistant", names)

    def test_model_config(self):
        config_id = self.db.save_model_config(
            name="GPT-4", provider="openai", model_id="gpt-4",
            api_key="sk-test", max_tokens=8192
        )
        self.assertIsNotNone(config_id)

        configs = self.db.list_model_configs()
        self.assertEqual(len(configs), 1)
        self.assertEqual(configs[0]["name"], "GPT-4")

    def test_test_results(self):
        prompt = self.db.create_prompt("Test Prompt", "Hello")
        result_id = self.db.add_test_result(
            prompt_id=prompt["id"], model_name="gpt-4",
            score=8.5, token_count=150, latency_ms=1200
        )
        self.assertIsNotNone(result_id)

        results = self.db.get_test_results(prompt["id"])
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["score"], 8.5)

    def test_export_import(self):
        self.db.create_prompt("Export Test", "Content 1", category="dev")
        self.db.create_prompt("Export Test 2", "Content 2", category="general")

        exported = self.db.export_prompts(format="json")
        data = json.loads(exported)
        self.assertEqual(len(data), 2)

        # Import into a new database
        new_db = Database(tempfile.mktemp(suffix=".db"))
        count = new_db.import_prompts(data)
        self.assertEqual(count, 2)

        imported = new_db.list_prompts()
        self.assertEqual(len(imported), 2)

    def test_stats(self):
        self.db.create_prompt("P1", "C1")
        self.db.create_prompt("P2", "C2", category="dev")
        self.db.init_builtin_templates()

        stats = self.db.get_stats()
        self.assertEqual(stats["total_prompts"], 2)
        self.assertGreater(stats["total_templates"], 0)


class TestPromptScorer(unittest.TestCase):
    """Test prompt quality scoring engine."""

    def test_empty_content(self):
        result = PromptScorer.score("")
        self.assertEqual(result["total"], 0)

    def test_none_content(self):
        result = PromptScorer.score(None)
        self.assertEqual(result["total"], 0)

    def test_simple_prompt(self):
        result = PromptScorer.score("Translate this text to French.")
        self.assertGreater(result["total"], 0)
        self.assertIn("clarity", result["breakdown"])
        self.assertIn("specificity", result["breakdown"])
        self.assertIn("structure", result["breakdown"])
        self.assertIn("variables", result["breakdown"])

    def test_structured_prompt(self):
        content = """# Code Review

Please review the following {{language}} code:

```{{language}}
{{code}}
```

## Requirements
1. Check for bugs
2. Check performance
3. Check security

For example, specifically look at edge cases."""
        result = PromptScorer.score(content)
        self.assertGreater(result["total"], 30)
        self.assertGreater(result["breakdown"]["structure"], 10)
        self.assertGreater(result["breakdown"]["specificity"], 5)

    def test_variable_extraction(self):
        content = "Hello {{name}}, welcome to {{place}}. Your role is {{role}}."
        variables = PromptScorer.extract_variables(content)
        self.assertEqual(set(variables), {"name", "place", "role"})

    def test_no_variables(self):
        variables = PromptScorer.extract_variables("No variables here")
        self.assertEqual(variables, [])

    def test_score_range(self):
        result = PromptScorer.score("Some content here")
        self.assertGreaterEqual(result["total"], 0)
        self.assertLessEqual(result["total"], 100)


class TestPromptDiff(unittest.TestCase):
    """Test prompt diff engine."""

    def test_identical_texts(self):
        sim = PromptDiff.similarity("hello world", "hello world")
        self.assertEqual(sim, 1.0)

    def test_different_texts(self):
        sim = PromptDiff.similarity("hello world", "goodbye world")
        self.assertLess(sim, 1.0)
        self.assertGreater(sim, 0.0)

    def test_empty_texts(self):
        sim = PromptDiff.similarity("", "")
        self.assertEqual(sim, 1.0)

    def test_compare_generates_diff(self):
        diff = PromptDiff.compare("line1\nline2\nline3", "line1\nmodified\nline3")
        self.assertIn("modified", diff)


class TestBuiltinTemplates(unittest.TestCase):
    """Test built-in template data integrity."""

    def test_templates_exist(self):
        self.assertGreater(len(BUILTIN_TEMPLATES), 0)

    def test_template_structure(self):
        for tpl in BUILTIN_TEMPLATES:
            self.assertIn("id", tpl)
            self.assertIn("name", tpl)
            self.assertIn("content", tpl)
            self.assertIn("category", tpl)
            self.assertIn("tags", tpl)
            self.assertIn("variables", tpl)
            self.assertIn("description", tpl)

    def test_template_variables_match(self):
        """Verify that declared variables match actual {{variables}} in content."""
        for tpl in BUILTIN_TEMPLATES:
            actual_vars = set(PromptScorer.extract_variables(tpl["content"]))
            declared_vars = set(tpl["variables"])
            self.assertEqual(actual_vars, declared_vars,
                           f"Template '{tpl['name']}' variable mismatch: "
                           f"actual={actual_vars}, declared={declared_vars}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
