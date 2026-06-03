"""
PromptForge-Studio — AI Prompt Intelligent Engineering Workbench
Lightweight, zero-dependency, local-first prompt lifecycle management platform.

Usage:
    python -m promptforge                    # Launch web UI on http://localhost:8765
    python -m promptforge --port 9000         # Custom port
    python -m promptforge --no-browser        # Don't auto-open browser
    python -m promptforge export --format json # Export prompts
    python -m promptforge import --file data.json  # Import prompts

Copyright (c) 2025 PromptForge Contributors
MIT License
"""

import argparse
import json
import os
import sys
import webbrowser
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import sqlite3
import uuid
import hashlib
import difflib
import re
import threading

# ─── Constants ────────────────────────────────────────────────────────────────

VERSION = "1.0.0"
DEFAULT_PORT = 8765
DB_NAME = "promptforge.db"
BUILTIN_TEMPLATES = [
    {
        "id": "tpl-code-review",
        "name": "Code Review Assistant",
        "category": "development",
        "tags": ["code", "review", "quality"],
        "content": "You are an expert code reviewer. Analyze the following {{language}} code for:\n1. **Bug risks** — potential runtime errors, edge cases\n2. **Performance** — inefficiencies, unnecessary allocations\n3. **Security** — vulnerabilities, injection risks\n4. **Style** — naming conventions, code organization\n\n```{{language}}\n{{code}}\n```\n\nProvide specific, actionable suggestions with line references.",
        "variables": ["language", "code"],
        "description": "Thorough code review with bug, performance, security and style analysis"
    },
    {
        "id": "tpl-summarize",
        "name": "Text Summarizer",
        "category": "writing",
        "tags": ["summary", "writing", "concise"],
        "content": "Summarize the following text in {{style}} style. Keep it under {{max_words}} words.\n\nKey requirements:\n- Preserve all critical facts and figures\n- Maintain the original tone\n- Highlight the main argument or conclusion\n\nText:\n{{text}}",
        "variables": ["style", "max_words", "text"],
        "description": "Flexible text summarization with configurable style and length"
    },
    {
        "id": "tpl-translate",
        "name": "Professional Translator",
        "category": "writing",
        "tags": ["translation", "multilingual", "localization"],
        "content": "Translate the following text from {{source_lang}} to {{target_lang}}.\n\nGuidelines:\n- Use natural, idiomatic expressions (not literal translation)\n- Preserve technical terms where appropriate\n- Maintain the original formatting and structure\n- Keep the tone consistent with the source material\n\nSource text:\n{{text}}",
        "variables": ["source_lang", "target_lang", "text"],
        "description": "Professional-grade translation preserving context and tone"
    },
    {
        "id": "tpl-api-doc",
        "name": "API Documentation Generator",
        "category": "development",
        "tags": ["api", "docs", "rest"],
        "content": "Generate comprehensive API documentation for the following {{framework}} endpoint.\n\nEndpoint: {{endpoint}}\nMethod: {{method}}\nDescription: {{description}}\n\nInclude:\n1. **Endpoint Overview** — purpose and usage\n2. **Request** — headers, parameters, body schema\n3. **Response** — success and error response formats\n4. **Examples** — curl command and code samples in Python, JavaScript\n5. **Error Codes** — all possible error responses\n\n{{additional_notes}}",
        "variables": ["framework", "endpoint", "method", "description", "additional_notes"],
        "description": "Auto-generate professional API documentation from endpoint details"
    },
    {
        "id": "tpl-data-analysis",
        "name": "Data Analysis Report",
        "category": "data",
        "tags": ["data", "analysis", "statistics"],
        "content": "Analyze the following dataset and generate a comprehensive report.\n\nDataset description: {{dataset_desc}}\nData sample:\n{{data_sample}}\n\nProvide:\n1. **Overview** — key statistics (count, mean, median, std dev)\n2. **Patterns** — trends, correlations, anomalies\n3. **Visualizations** — recommended chart types and what they'd show\n4. **Insights** — top 5 actionable findings\n5. **Recommendations** — next steps for deeper analysis\n\nFocus area: {{focus_area}}",
        "variables": ["dataset_desc", "data_sample", "focus_area"],
        "description": "Structured data analysis with statistical insights and recommendations"
    },
    {
        "id": "tpl-email",
        "name": "Professional Email Composer",
        "category": "communication",
        "tags": ["email", "professional", "business"],
        "content": "Compose a {{tone}} email for the following scenario:\n\nRecipient: {{recipient_role}}\nSubject context: {{subject_context}}\nKey points to cover:\n{{key_points}}\n\nRequirements:\n- Professional yet {{tone}} tone\n- Clear call-to-action\n- Concise (under 200 words)\n- Appropriate salutation and sign-off",
        "variables": ["tone", "recipient_role", "subject_context", "key_points"],
        "description": "Generate professional emails with configurable tone and context"
    },
    {
        "id": "tpl-test-gen",
        "name": "Unit Test Generator",
        "category": "development",
        "tags": ["testing", "unit-test", "automation"],
        "content": "Generate comprehensive unit tests for the following {{language}} code using {{framework}}.\n\n```{{language}}\n{{code}}\n```\n\nRequirements:\n1. Test all public methods/functions\n2. Cover edge cases and boundary conditions\n3. Include happy path and error scenarios\n4. Use descriptive test names\n5. Add comments explaining complex test logic\n6. Mock external dependencies appropriately",
        "variables": ["language", "framework", "code"],
        "description": "Auto-generate thorough unit tests with edge case coverage"
    },
    {
        "id": "tpl-sql-query",
        "name": "SQL Query Builder",
        "category": "data",
        "tags": ["sql", "database", "query"],
        "content": "Generate an optimized SQL query for the following requirement:\n\nDatabase type: {{db_type}}\nTable structure:\n{{table_schema}}\n\nRequirement: {{requirement}}\n\nProvide:\n1. The SQL query with proper formatting\n2. Explanation of the query logic\n3. Performance considerations\n4. Index recommendations if applicable",
        "variables": ["db_type", "table_schema", "requirement"],
        "description": "Build optimized SQL queries from natural language requirements"
    }
]


# ─── Database Layer ──────────────────────────────────────────────────────────

class Database:
    """SQLite database manager for PromptForge data persistence."""

    def __init__(self, db_path=None):
        self.db_path = db_path or os.path.join(os.path.dirname(os.path.abspath(__file__)), DB_NAME)
        self._lock = threading.Lock()
        self._init_db()

    def _get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_db(self):
        with self._lock:
            conn = self._get_conn()
            try:
                conn.executescript("""
                    CREATE TABLE IF NOT EXISTS prompts (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        content TEXT NOT NULL,
                        category TEXT DEFAULT 'general',
                        tags TEXT DEFAULT '[]',
                        variables TEXT DEFAULT '[]',
                        description TEXT DEFAULT '',
                        version INTEGER DEFAULT 1,
                        parent_id TEXT,
                        is_template INTEGER DEFAULT 0,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        metadata TEXT DEFAULT '{}'
                    );

                    CREATE TABLE IF NOT EXISTS prompt_versions (
                        id TEXT PRIMARY KEY,
                        prompt_id TEXT NOT NULL,
                        version INTEGER NOT NULL,
                        content TEXT NOT NULL,
                        change_note TEXT DEFAULT '',
                        created_at TEXT NOT NULL,
                        FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE
                    );

                    CREATE TABLE IF NOT EXISTS test_results (
                        id TEXT PRIMARY KEY,
                        prompt_id TEXT NOT NULL,
                        prompt_version INTEGER DEFAULT 1,
                        model_name TEXT DEFAULT '',
                        input_text TEXT DEFAULT '',
                        output_text TEXT DEFAULT '',
                        score REAL DEFAULT 0,
                        token_count INTEGER DEFAULT 0,
                        latency_ms INTEGER DEFAULT 0,
                        cost_usd REAL DEFAULT 0,
                        notes TEXT DEFAULT '',
                        created_at TEXT NOT NULL,
                        FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE
                    );

                    CREATE TABLE IF NOT EXISTS model_configs (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        provider TEXT NOT NULL,
                        api_key TEXT DEFAULT '',
                        api_base TEXT DEFAULT '',
                        model_id TEXT NOT NULL,
                        max_tokens INTEGER DEFAULT 4096,
                        temperature REAL DEFAULT 0.7,
                        is_default INTEGER DEFAULT 0,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS api_logs (
                        id TEXT PRIMARY KEY,
                        model_config_id TEXT,
                        prompt_id TEXT,
                        request_tokens INTEGER DEFAULT 0,
                        response_tokens INTEGER DEFAULT 0,
                        total_tokens INTEGER DEFAULT 0,
                        latency_ms INTEGER DEFAULT 0,
                        cost_usd REAL DEFAULT 0,
                        status TEXT DEFAULT 'success',
                        error_message TEXT DEFAULT '',
                        created_at TEXT NOT NULL
                    );

                    CREATE INDEX IF NOT EXISTS idx_prompts_category ON prompts(category);
                    CREATE INDEX IF NOT EXISTS idx_prompts_template ON prompts(is_template);
                    CREATE INDEX IF NOT EXISTS idx_versions_prompt ON prompt_versions(prompt_id);
                    CREATE INDEX IF NOT EXISTS idx_tests_prompt ON test_results(prompt_id);
                    CREATE INDEX IF NOT EXISTS idx_logs_created ON api_logs(created_at);
                """)
                conn.commit()
            finally:
                conn.close()

    # ── Prompt CRUD ──

    def create_prompt(self, name, content, category="general", tags=None,
                      variables=None, description="", parent_id=None, metadata=None):
        with self._lock:
            conn = self._get_conn()
            try:
                prompt_id = str(uuid.uuid4())[:8]
                now = datetime.utcnow().isoformat()
                tags_str = json.dumps(tags or [], ensure_ascii=False)
                vars_str = json.dumps(variables or [], ensure_ascii=False)
                meta_str = json.dumps(metadata or {}, ensure_ascii=False)

                conn.execute(
                    "INSERT INTO prompts (id, name, content, category, tags, variables, description, parent_id, created_at, updated_at, metadata) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (prompt_id, name, content, category, tags_str, vars_str, description, parent_id, now, now, meta_str)
                )
                conn.execute(
                    "INSERT INTO prompt_versions (id, prompt_id, version, content, change_note, created_at) VALUES (?,?,?,?,?,?)",
                    (str(uuid.uuid4())[:8], prompt_id, 1, content, "Initial version", now)
                )
                conn.commit()
                return self.get_prompt(prompt_id)
            finally:
                conn.close()

    def get_prompt(self, prompt_id):
        conn = self._get_conn()
        try:
            row = conn.execute("SELECT * FROM prompts WHERE id = ?", (prompt_id,)).fetchone()
            if row:
                return dict(row)
            return None
        finally:
            conn.close()

    def list_prompts(self, category=None, search=None, is_template=None, limit=100, offset=0):
        conn = self._get_conn()
        try:
            query = "SELECT * FROM prompts WHERE 1=1"
            params = []
            if category and category != "all":
                query += " AND category = ?"
                params.append(category)
            if search:
                query += " AND (name LIKE ? OR content LIKE ? OR description LIKE ?)"
                params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
            if is_template is not None:
                query += " AND is_template = ?"
                params.append(1 if is_template else 0)
            query += " ORDER BY updated_at DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def update_prompt(self, prompt_id, **kwargs):
        with self._lock:
            conn = self._get_conn()
            try:
                prompt = self.get_prompt(prompt_id)
                if not prompt:
                    return None

                allowed = {"name", "content", "category", "tags", "variables", "description", "metadata"}
                updates = {k: v for k, v in kwargs.items() if k in allowed}

                if not updates:
                    return prompt

                # Auto-version if content changed
                if "content" in updates and updates["content"] != prompt["content"]:
                    new_version = prompt["version"] + 1
                    updates["version"] = new_version
                    now = datetime.utcnow().isoformat()
                    conn.execute(
                        "INSERT INTO prompt_versions (id, prompt_id, version, content, change_note, created_at) VALUES (?,?,?,?,?,?)",
                        (str(uuid.uuid4())[:8], prompt_id, new_version, updates["content"],
                         kwargs.get("change_note", "Updated content"), now)
                    )

                updates["updated_at"] = datetime.utcnow().isoformat()

                set_clause = ", ".join(f"{k} = ?" for k in updates)
                values = list(updates.values()) + [prompt_id]
                conn.execute(f"UPDATE prompts SET {set_clause} WHERE id = ?", values)
                conn.commit()
                return self.get_prompt(prompt_id)
            finally:
                conn.close()

    def delete_prompt(self, prompt_id):
        with self._lock:
            conn = self._get_conn()
            try:
                conn.execute("DELETE FROM prompts WHERE id = ?", (prompt_id,))
                conn.commit()
                return True
            finally:
                conn.close()

    def get_prompt_versions(self, prompt_id):
        conn = self._get_conn()
        try:
            rows = conn.execute(
                "SELECT * FROM prompt_versions WHERE prompt_id = ? ORDER BY version DESC",
                (prompt_id,)
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def duplicate_prompt(self, prompt_id, new_name=None):
        prompt = self.get_prompt(prompt_id)
        if not prompt:
            return None
        name = new_name or f"{prompt['name']} (Copy)"
        return self.create_prompt(
            name=name,
            content=prompt["content"],
            category=prompt["category"],
            tags=json.loads(prompt.get("tags", "[]")),
            variables=json.loads(prompt.get("variables", "[]")),
            description=prompt.get("description", ""),
            parent_id=prompt_id
        )

    # ── Test Results ──

    def add_test_result(self, prompt_id, prompt_version=1, model_name="", input_text="",
                        output_text="", score=0, token_count=0, latency_ms=0, cost_usd=0, notes=""):
        with self._lock:
            conn = self._get_conn()
            try:
                result_id = str(uuid.uuid4())[:8]
                now = datetime.utcnow().isoformat()
                conn.execute(
                    "INSERT INTO test_results (id, prompt_id, prompt_version, model_name, input_text, output_text, score, token_count, latency_ms, cost_usd, notes, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (result_id, prompt_id, prompt_version, model_name, input_text, output_text,
                     score, token_count, latency_ms, cost_usd, notes, now)
                )
                conn.commit()
                return result_id
            finally:
                conn.close()

    def get_test_results(self, prompt_id, limit=50):
        conn = self._get_conn()
        try:
            rows = conn.execute(
                "SELECT * FROM test_results WHERE prompt_id = ? ORDER BY created_at DESC LIMIT ?",
                (prompt_id, limit)
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    # ── Model Configs ──

    def save_model_config(self, name, provider, api_key="", api_base="", model_id="",
                          max_tokens=4096, temperature=0.7, is_default=0):
        with self._lock:
            conn = self._get_conn()
            try:
                config_id = str(uuid.uuid4())[:8]
                now = datetime.utcnow().isoformat()
                if is_default:
                    conn.execute("UPDATE model_configs SET is_default = 0")
                conn.execute(
                    "INSERT INTO model_configs (id, name, provider, api_key, api_base, model_id, max_tokens, temperature, is_default, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (config_id, name, provider, api_key, api_base, model_id, max_tokens, temperature, is_default, now, now)
                )
                conn.commit()
                return config_id
            finally:
                conn.close()

    def list_model_configs(self):
        conn = self._get_conn()
        try:
            rows = conn.execute("SELECT id, name, provider, api_base, model_id, max_tokens, temperature, is_default FROM model_configs ORDER BY is_default DESC, created_at DESC").fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def delete_model_config(self, config_id):
        with self._lock:
            conn = self._get_conn()
            try:
                conn.execute("DELETE FROM model_configs WHERE id = ?", (config_id,))
                conn.commit()
                return True
            finally:
                conn.close()

    # ── Statistics ──

    def get_stats(self):
        conn = self._get_conn()
        try:
            total_prompts = conn.execute("SELECT COUNT(*) FROM prompts WHERE is_template = 0").fetchone()[0]
            total_templates = conn.execute("SELECT COUNT(*) FROM prompts WHERE is_template = 1").fetchone()[0]
            total_tests = conn.execute("SELECT COUNT(*) FROM test_results").fetchone()[0]
            total_versions = conn.execute("SELECT COUNT(*) FROM prompt_versions").fetchone()[0]
            categories = conn.execute(
                "SELECT category, COUNT(*) as count FROM prompts WHERE is_template = 0 GROUP BY category ORDER BY count DESC"
            ).fetchall()
            recent = conn.execute(
                "SELECT * FROM prompts WHERE is_template = 0 ORDER BY updated_at DESC LIMIT 5"
            ).fetchall()

            return {
                "total_prompts": total_prompts,
                "total_templates": total_templates,
                "total_tests": total_tests,
                "total_versions": total_versions,
                "categories": [dict(r) for r in categories],
                "recent_prompts": [dict(r) for r in recent]
            }
        finally:
            conn.close()

    # ── Import / Export ──

    def export_prompts(self, format="json", category=None):
        prompts = self.list_prompts(category=category, limit=10000)
        if format == "json":
            return json.dumps(prompts, indent=2, ensure_ascii=False)
        elif format == "markdown":
            lines = ["# PromptForge-Studio Export\n"]
            for p in prompts:
                lines.append(f"## {p['name']}\n")
                lines.append(f"**Category:** {p['category']} | **Version:** {p['version']}\n")
                if p.get('description'):
                    lines.append(f"**Description:** {p['description']}\n")
                lines.append(f"**Tags:** {p.get('tags', '[]')}\n")
                lines.append(f"\n```\n{p['content']}\n```\n")
                lines.append("---\n")
            return "\n".join(lines)
        return "[]"

    def import_prompts(self, data, format="json"):
        if format == "json":
            if isinstance(data, str):
                items = json.loads(data)
            else:
                items = data
            count = 0
            for item in items:
                if isinstance(item, dict) and "name" in item and "content" in item:
                    self.create_prompt(
                        name=item["name"],
                        content=item["content"],
                        category=item.get("category", "general"),
                        tags=item.get("tags", []),
                        variables=item.get("variables", []),
                        description=item.get("description", "")
                    )
                    count += 1
            return count
        return 0

    def init_builtin_templates(self):
        """Load built-in templates if not already present."""
        existing = self.list_prompts(is_template=True, limit=1000)
        existing_ids = {p["name"] for p in existing}
        for tpl in BUILTIN_TEMPLATES:
            if tpl["name"] not in existing_ids:
                self.create_prompt(
                    name=tpl["name"],
                    content=tpl["content"],
                    category=tpl["category"],
                    tags=tpl["tags"],
                    variables=tpl["variables"],
                    description=tpl["description"]
                )
                # Mark as template
                conn = self._get_conn()
                try:
                    conn.execute("UPDATE prompts SET is_template = 1 ORDER BY rowid DESC LIMIT 1")
                    conn.commit()
                finally:
                    conn.close()


# ─── Prompt Quality Scorer ───────────────────────────────────────────────────

class PromptScorer:
    """Evaluate prompt quality based on multiple dimensions."""

    @staticmethod
    def score(content):
        """Return a quality score (0-100) and breakdown."""
        if not content or not content.strip():
            return {"total": 0, "breakdown": {}}

        scores = {}
        text = content.strip()

        # 1. Clarity (0-25): sentence structure, readability
        clarity = min(25, len(text.split()) / 10)
        if any(c in text for c in [".", "!", "?"]):
            clarity = min(25, clarity + 5)
        if "\n" in text:
            clarity = min(25, clarity + 3)
        scores["clarity"] = round(clarity, 1)

        # 2. Specificity (0-25): concrete instructions, examples
        specificity = 0
        specific_words = ["example", "specifically", "for instance", "such as", "e.g.", "i.e.",
                         "step", "first", "second", "finally", "ensure", "must", "should"]
        specificity = min(25, sum(3 for w in specific_words if w.lower() in text.lower()))
        if "```" in text:
            specificity = min(25, specificity + 8)
        scores["specificity"] = round(specificity, 1)

        # 3. Structure (0-25): formatting, sections
        structure = 0
        if any(text.startswith(m) for m in ["#", "##", "###", "1.", "-", "*"]):
            structure += 5
        structure += min(10, text.count("\n") * 0.5)
        if "**" in text:
            structure += 5
        if any(marker in text for marker in ["---", "===", "```"]):
            structure += 5
        scores["structure"] = round(min(25, structure), 1)

        # 4. Variables (0-25): parameterization capability
        var_pattern = r"\{\{[\w]+\}\}"
        variables = re.findall(var_pattern, text)
        var_score = min(25, len(variables) * 8)
        scores["variables"] = round(var_score, 1)

        total = sum(scores.values())
        return {"total": round(total, 1), "breakdown": scores, "variables": variables}

    @staticmethod
    def extract_variables(content):
        """Extract {{variable}} placeholders from prompt content."""
        return list(set(re.findall(r"\{\{(\w+)\}\}", content)))


# ─── Diff Engine ──────────────────────────────────────────────────────────────

class PromptDiff:
    """Compare two versions of a prompt and generate a unified diff."""

    @staticmethod
    def compare(old_content, new_content):
        old_lines = old_content.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)
        diff = difflib.unified_diff(old_lines, new_lines, fromfile="v(old)", tofile="v(new)", lineterm="")
        return "".join(diff)

    @staticmethod
    def similarity(text1, text2):
        """Calculate similarity ratio between two texts (0-1)."""
        return difflib.SequenceMatcher(None, text1, text2).ratio()


# ─── HTTP Handler ────────────────────────────────────────────────────────────

db = None


class PromptForgeHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the PromptForge web UI and API."""

    def log_message(self, format, *args):
        """Suppress default HTTP logging for cleaner output."""
        pass

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, default=str).encode("utf-8"))

    def _send_html(self, html_content):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html_content.encode("utf-8"))

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > 0:
            return self.rfile.read(length).decode("utf-8")
        return ""

    def _parse_path(self):
        parsed = urlparse(self.path)
        return parsed.path, parse_qs(parsed.query)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path, query = self._parse_path()

        # API Routes
        if path == "/api/stats":
            self._send_json(db.get_stats())
        elif path == "/api/prompts":
            category = query.get("category", [None])[0]
            search = query.get("search", [None])[0]
            is_template = query.get("template", [None])[0]
            if is_template is not None:
                is_template = is_template == "1"
            self._send_json(db.list_prompts(category=category, search=search, is_template=is_template))
        elif path.startswith("/api/prompts/") and path.count("/") == 3:
            prompt_id = path.split("/")[3]
            prompt = db.get_prompt(prompt_id)
            if prompt:
                self._send_json(prompt)
            else:
                self._send_json({"error": "Prompt not found"}, 404)
        elif path.startswith("/api/prompts/") and "/versions" in path:
            prompt_id = path.split("/")[3]
            self._send_json(db.get_prompt_versions(prompt_id))
        elif path.startswith("/api/prompts/") and "/tests" in path:
            prompt_id = path.split("/")[3]
            self._send_json(db.get_test_results(prompt_id))
        elif path == "/api/models":
            self._send_json(db.list_model_configs())
        elif path == "/api/templates":
            self._send_json(db.list_prompts(is_template=True))
        elif path == "/api/export":
            fmt = query.get("format", ["json"])[0]
            category = query.get("category", [None])[0]
            content = db.export_prompts(format=fmt, category=category)
            if fmt == "markdown":
                self.send_response(200)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                self.end_headers()
                self.wfile.write(content.encode("utf-8"))
            else:
                self._send_json(json.loads(content))
        elif path == "/api/score":
            text = query.get("text", [""])[0]
            self._send_json(PromptScorer.score(text))
        elif path == "/api/diff":
            old = query.get("old", [""])[0]
            new = query.get("new", [""])[0]
            self._send_json({"diff": PromptDiff.compare(old, new), "similarity": PromptDiff.similarity(old, new)})
        # Static files
        elif path == "/" or path == "/index.html":
            self._send_html(get_index_html())
        elif path == "/style.css":
            self.send_response(200)
            self.send_header("Content-Type", "text/css; charset=utf-8")
            self.end_headers()
            self.wfile.write(get_style_css().encode("utf-8"))
        elif path == "/app.js":
            self.send_response(200)
            self.send_header("Content-Type", "application/javascript; charset=utf-8")
            self.end_headers()
            self.wfile.write(get_app_js().encode("utf-8"))
        elif path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
        else:
            self._send_html(get_index_html())

    def do_POST(self):
        path, _ = self._parse_path()
        body = self._read_body()

        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON"}, 400)
            return

        if path == "/api/prompts":
            required = ["name", "content"]
            if not all(k in data for k in required):
                self._send_json({"error": "Missing required fields: name, content"}, 400)
                return
            result = db.create_prompt(
                name=data["name"],
                content=data["content"],
                category=data.get("category", "general"),
                tags=data.get("tags", []),
                variables=data.get("variables", []),
                description=data.get("description", "")
            )
            self._send_json(result, 201)

        elif path.startswith("/api/prompts/") and "/duplicate" in path:
            prompt_id = path.split("/")[3]
            result = db.duplicate_prompt(prompt_id, data.get("name"))
            if result:
                self._send_json(result, 201)
            else:
                self._send_json({"error": "Prompt not found"}, 404)

        elif path.startswith("/api/prompts/") and "/test" in path:
            prompt_id = path.split("/")[3]
            result_id = db.add_test_result(
                prompt_id=prompt_id,
                prompt_version=data.get("version", 1),
                model_name=data.get("model_name", ""),
                input_text=data.get("input_text", ""),
                output_text=data.get("output_text", ""),
                score=data.get("score", 0),
                token_count=data.get("token_count", 0),
                latency_ms=data.get("latency_ms", 0),
                cost_usd=data.get("cost_usd", 0),
                notes=data.get("notes", "")
            )
            self._send_json({"id": result_id}, 201)

        elif path.startswith("/api/prompts/") and "/versions/restore" in path:
            parts = path.split("/")
            prompt_id = parts[3]
            version_content = data.get("content", "")
            if version_content:
                result = db.update_prompt(prompt_id, content=version_content,
                                           change_note=f"Restored to version {data.get('version', '?')}")
                self._send_json(result)
            else:
                self._send_json({"error": "No content provided"}, 400)

        elif path == "/api/models":
            if not all(k in data for k in ["name", "provider", "model_id"]):
                self._send_json({"error": "Missing required fields: name, provider, model_id"}, 400)
                return
            config_id = db.save_model_config(
                name=data["name"],
                provider=data["provider"],
                api_key=data.get("api_key", ""),
                api_base=data.get("api_base", ""),
                model_id=data["model_id"],
                max_tokens=data.get("max_tokens", 4096),
                temperature=data.get("temperature", 0.7),
                is_default=data.get("is_default", 0)
            )
            self._send_json({"id": config_id}, 201)

        elif path == "/api/import":
            count = db.import_prompts(data.get("data", []))
            self._send_json({"imported": count})

        else:
            self._send_json({"error": "Not found"}, 404)

    def do_PUT(self):
        path, _ = self._parse_path()
        body = self._read_body()

        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON"}, 400)
            return

        if path.startswith("/api/prompts/"):
            prompt_id = path.split("/")[3]
            result = db.update_prompt(prompt_id, **data)
            if result:
                self._send_json(result)
            else:
                self._send_json({"error": "Prompt not found"}, 404)
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_DELETE(self):
        path, _ = self._parse_path()

        if path.startswith("/api/prompts/"):
            prompt_id = path.split("/")[3]
            if db.delete_prompt(prompt_id):
                self._send_json({"deleted": True})
            else:
                self._send_json({"error": "Prompt not found"}, 404)
        elif path.startswith("/api/models/"):
            config_id = path.split("/")[3]
            if db.delete_model_config(config_id):
                self._send_json({"deleted": True})
            else:
                self._send_json({"error": "Config not found"}, 404)
        else:
            self._send_json({"error": "Not found"}, 404)


# ─── HTML/CSS/JS Templates ───────────────────────────────────────────────────

def get_index_html():
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PromptForge Studio</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div id="app">
        <aside id="sidebar">
            <div class="logo">
                <span class="logo-icon">&#128296;</span>
                <span class="logo-text">PromptForge</span>
                <span class="logo-ver">v1.0</span>
            </div>
            <nav class="nav-menu">
                <a href="#" class="nav-item active" data-view="dashboard">
                    <span>&#128202;</span> Dashboard
                </a>
                <a href="#" class="nav-item" data-view="prompts">
                    <span>&#128221;</span> My Prompts
                </a>
                <a href="#" class="nav-item" data-view="templates">
                    <span>&#127912;</span> Templates
                </a>
                <a href="#" class="nav-item" data-view="editor">
                    <span>&#9999;&#65039;</span> Editor
                </a>
                <a href="#" class="nav-item" data-view="testing">
                    <span>&#129489;</span> A/B Testing
                </a>
                <a href="#" class="nav-item" data-view="models">
                    <span>&#129302;</span> Models
                </a>
                <a href="#" class="nav-item" data-view="import-export">
                    <span>&#128230;</span> Import/Export
                </a>
            </nav>
            <div class="sidebar-footer">
                <div class="quick-stats" id="quick-stats"></div>
            </div>
        </aside>
        <main id="main-content">
            <header id="top-bar">
                <div class="search-box">
                    <input type="text" id="global-search" placeholder="Search prompts..." />
                </div>
                <div class="top-actions">
                    <button class="btn btn-primary" onclick="showView('editor');loadEditor();">&#10010; New Prompt</button>
                </div>
            </header>
            <div id="view-container"></div>
        </main>
    </div>
    <div id="modal-overlay" class="modal-overlay hidden"></div>
    <div id="modal" class="modal hidden"></div>
    <script src="app.js"></script>
</body>
</html>"""


def get_style_css():
    return """:root {
    --bg-primary: #0f1117;
    --bg-secondary: #1a1d27;
    --bg-tertiary: #242836;
    --bg-card: #1e2230;
    --text-primary: #e4e6f0;
    --text-secondary: #8b8fa3;
    --text-muted: #5a5e72;
    --accent: #6c5ce7;
    --accent-hover: #7f71eb;
    --accent-light: rgba(108, 92, 231, 0.15);
    --success: #00b894;
    --warning: #fdcb6e;
    --danger: #e17055;
    --info: #74b9ff;
    --border: #2d3148;
    --radius: 8px;
    --shadow: 0 2px 12px rgba(0,0,0,0.3);
    --transition: all 0.2s ease;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg-primary);
    color: var(--text-primary);
    line-height: 1.6;
    overflow: hidden;
    height: 100vh;
}

#app { display: flex; height: 100vh; }

/* Sidebar */
#sidebar {
    width: 240px;
    background: var(--bg-secondary);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
}

.logo {
    padding: 20px 16px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 8px;
}

.logo-icon { font-size: 24px; }
.logo-text { font-size: 18px; font-weight: 700; color: var(--accent); }
.logo-ver { font-size: 11px; color: var(--text-muted); margin-left: auto; }

.nav-menu { padding: 12px 8px; flex: 1; overflow-y: auto; }

.nav-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    color: var(--text-secondary);
    text-decoration: none;
    border-radius: var(--radius);
    transition: var(--transition);
    font-size: 14px;
    margin-bottom: 2px;
}

.nav-item:hover { background: var(--bg-tertiary); color: var(--text-primary); }
.nav-item.active { background: var(--accent-light); color: var(--accent); font-weight: 600; }

.sidebar-footer {
    padding: 12px 16px;
    border-top: 1px solid var(--border);
}

.quick-stats { font-size: 12px; color: var(--text-muted); }
.quick-stats span { color: var(--accent); font-weight: 600; }

/* Main Content */
#main-content { flex: 1; display: flex; flex-direction: column; overflow: hidden; }

#top-bar {
    padding: 12px 24px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 16px;
    background: var(--bg-secondary);
}

.search-box { flex: 1; max-width: 400px; }

.search-box input {
    width: 100%;
    padding: 8px 14px;
    background: var(--bg-tertiary);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    color: var(--text-primary);
    font-size: 14px;
    outline: none;
    transition: var(--transition);
}

.search-box input:focus { border-color: var(--accent); }

.top-actions { margin-left: auto; display: flex; gap: 8px; }

#view-container { flex: 1; overflow-y: auto; padding: 24px; }

/* Buttons */
.btn {
    padding: 8px 16px;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    background: var(--bg-tertiary);
    color: var(--text-primary);
    font-size: 13px;
    cursor: pointer;
    transition: var(--transition);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    text-decoration: none;
}

.btn:hover { border-color: var(--accent); color: var(--accent); }
.btn-primary { background: var(--accent); border-color: var(--accent); color: #fff; }
.btn-primary:hover { background: var(--accent-hover); }
.btn-danger { border-color: var(--danger); color: var(--danger); }
.btn-danger:hover { background: var(--danger); color: #fff; }
.btn-sm { padding: 4px 10px; font-size: 12px; }
.btn-success { border-color: var(--success); color: var(--success); }

/* Cards */
.card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    margin-bottom: 16px;
    transition: var(--transition);
}

.card:hover { border-color: var(--accent); }

.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.card-title { font-size: 16px; font-weight: 600; }
.card-meta { font-size: 12px; color: var(--text-muted); }

/* Grid */
.grid { display: grid; gap: 16px; }
.grid-2 { grid-template-columns: repeat(2, 1fr); }
.grid-3 { grid-template-columns: repeat(3, 1fr); }
.grid-4 { grid-template-columns: repeat(4, 1fr); }

/* Stats Cards */
.stat-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    text-align: center;
}

.stat-value { font-size: 32px; font-weight: 700; color: var(--accent); }
.stat-label { font-size: 13px; color: var(--text-secondary); margin-top: 4px; }

/* Tags */
.tag {
    display: inline-block;
    padding: 2px 8px;
    background: var(--accent-light);
    color: var(--accent);
    border-radius: 12px;
    font-size: 11px;
    margin: 2px;
}

.tag-success { background: rgba(0,184,148,0.15); color: var(--success); }
.tag-warning { background: rgba(253,203,110,0.15); color: var(--warning); }
.tag-info { background: rgba(116,185,255,0.15); color: var(--info); }

/* Form */
.form-group { margin-bottom: 16px; }
.form-label { display: block; font-size: 13px; color: var(--text-secondary); margin-bottom: 6px; font-weight: 500; }

.form-input, .form-textarea, .form-select {
    width: 100%;
    padding: 10px 14px;
    background: var(--bg-tertiary);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    color: var(--text-primary);
    font-size: 14px;
    font-family: inherit;
    outline: none;
    transition: var(--transition);
}

.form-input:focus, .form-textarea:focus, .form-select:focus { border-color: var(--accent); }
.form-textarea { min-height: 200px; resize: vertical; font-family: 'SF Mono', 'Fira Code', monospace; line-height: 1.5; }
.form-select { cursor: pointer; }

/* Table */
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 10px 14px; text-align: left; border-bottom: 1px solid var(--border); font-size: 13px; }
th { color: var(--text-secondary); font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; }
tr:hover td { background: var(--bg-tertiary); }

/* Score Bar */
.score-bar { height: 8px; background: var(--bg-tertiary); border-radius: 4px; overflow: hidden; }
.score-fill { height: 100%; border-radius: 4px; transition: width 0.3s ease; }
.score-excellent { background: var(--success); }
.score-good { background: var(--info); }
.score-fair { background: var(--warning); }
.score-poor { background: var(--danger); }

/* Modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.6); z-index: 100; display: flex; align-items: center; justify-content: center; }
.modal {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 24px;
    max-width: 600px;
    width: 90%;
    max-height: 80vh;
    overflow-y: auto;
    box-shadow: var(--shadow);
}
.modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.modal-title { font-size: 18px; font-weight: 600; }
.modal-close { background: none; border: none; color: var(--text-muted); font-size: 20px; cursor: pointer; }
.modal-close:hover { color: var(--text-primary); }

.hidden { display: none !important; }

/* Editor Layout */
.editor-layout { display: grid; grid-template-columns: 1fr 300px; gap: 16px; height: calc(100vh - 140px); }
.editor-main { display: flex; flex-direction: column; overflow: hidden; }
.editor-sidebar { overflow-y: auto; }

/* Prompt List Item */
.prompt-item {
    padding: 14px 16px;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    cursor: pointer;
    transition: var(--transition);
    margin-bottom: 8px;
}

.prompt-item:hover { border-color: var(--accent); background: var(--accent-light); }
.prompt-item-name { font-weight: 600; font-size: 14px; }
.prompt-item-desc { font-size: 12px; color: var(--text-muted); margin-top: 4px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.prompt-item-meta { display: flex; gap: 8px; margin-top: 8px; align-items: center; }

/* Version Item */
.version-item {
    padding: 10px 12px;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    margin-bottom: 6px;
    font-size: 12px;
}

.version-item:hover { border-color: var(--accent); }

/* Diff View */
.diff-view {
    background: var(--bg-tertiary);
    border-radius: var(--radius);
    padding: 16px;
    font-family: monospace;
    font-size: 13px;
    white-space: pre-wrap;
    overflow-x: auto;
    max-height: 400px;
    overflow-y: auto;
}

.diff-add { color: var(--success); background: rgba(0,184,148,0.1); }
.diff-remove { color: var(--danger); background: rgba(225,112,85,0.1); }

/* Empty State */
.empty-state {
    text-align: center;
    padding: 60px 20px;
    color: var(--text-muted);
}

.empty-state-icon { font-size: 48px; margin-bottom: 16px; }
.empty-state-text { font-size: 16px; margin-bottom: 8px; }
.empty-state-sub { font-size: 13px; }

/* Toast */
.toast {
    position: fixed;
    bottom: 20px;
    right: 20px;
    padding: 12px 20px;
    background: var(--bg-card);
    border: 1px solid var(--accent);
    border-radius: var(--radius);
    color: var(--text-primary);
    font-size: 14px;
    z-index: 200;
    animation: slideIn 0.3s ease;
}

@keyframes slideIn {
    from { transform: translateY(20px); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
}

/* Responsive */
@media (max-width: 768px) {
    #sidebar { width: 60px; }
    .logo-text, .logo-ver, .nav-item span:not(:first-child) { display: none; }
    .nav-item { justify-content: center; padding: 10px; }
    .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; }
    .editor-layout { grid-template-columns: 1fr; }
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }
"""


def get_app_js():
    return """"use strict";

// ─── State ────────────────────────────────────────────────────────────────
const state = {
    currentView: 'dashboard',
    prompts: [],
    templates: [],
    models: [],
    currentPrompt: null,
    searchQuery: ''
};

// ─── API Helper ──────────────────────────────────────────────────────────
async function api(path, options = {}) {
    const opts = {
        headers: { 'Content-Type': 'application/json' },
        ...options
    };
    if (opts.body && typeof opts.body === 'object') {
        opts.body = JSON.stringify(opts.body);
    }
    try {
        const res = await fetch(path, opts);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || 'Request failed');
        return data;
    } catch (e) {
        showToast('Error: ' + e.message, 'error');
        return null;
    }
}

// ─── Navigation ────────────────────────────────────────────────────────
function showView(viewName) {
    state.currentView = viewName;
    document.querySelectorAll('.nav-item').forEach(n => {
        n.classList.toggle('active', n.dataset.view === viewName);
    });
    renderView(viewName);
}

document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', e => {
        e.preventDefault();
        showView(item.dataset.view);
    });
});

async function renderView(view) {
    const container = document.getElementById('view-container');
    switch (view) {
        case 'dashboard': await renderDashboard(container); break;
        case 'prompts': await renderPrompts(container); break;
        case 'templates': await renderTemplates(container); break;
        case 'editor': renderEditor(container); break;
        case 'testing': await renderTesting(container); break;
        case 'models': await renderModels(container); break;
        case 'import-export': renderImportExport(container); break;
    }
}

// ─── Dashboard ──────────────────────────────────────────────────────────
async function renderDashboard(el) {
    const stats = await api('/api/stats');
    if (!stats) return;

    el.innerHTML = `
        <h2 style="margin-bottom:20px;font-size:22px;">&#128202; Dashboard</h2>
        <div class="grid grid-4" style="margin-bottom:24px;">
            <div class="stat-card"><div class="stat-value">${stats.total_prompts}</div><div class="stat-label">My Prompts</div></div>
            <div class="stat-card"><div class="stat-value">${stats.total_templates}</div><div class="stat-label">Templates</div></div>
            <div class="stat-card"><div class="stat-value">${stats.total_tests}</div><div class="stat-label">Test Runs</div></div>
            <div class="stat-card"><div class="stat-value">${stats.total_versions}</div><div class="stat-label">Versions</div></div>
        </div>
        <div class="grid grid-2">
            <div class="card">
                <div class="card-header"><span class="card-title">&#128200; Categories</span></div>
                ${stats.categories.length ? stats.categories.map(c => `
                    <div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid var(--border);">
                        <span>${c.category}</span><span class="tag">${c.count}</span>
                    </div>
                `).join('') : '<div class="empty-state"><div class="empty-state-text">No data yet</div></div>'}
            </div>
            <div class="card">
                <div class="card-header"><span class="card-title">&#128340; Recent Prompts</span></div>
                ${stats.recent_prompts.length ? stats.recent_prompts.map(p => `
                    <div class="prompt-item" onclick="editPrompt('${p.id}')">
                        <div class="prompt-item-name">${esc(p.name)}</div>
                        <div class="prompt-item-desc">${esc((p.description || p.content).substring(0, 80))}</div>
                        <div class="prompt-item-meta">
                            <span class="tag tag-info">${p.category}</span>
                            <span class="card-meta">v${p.version}</span>
                        </div>
                    </div>
                `).join('') : '<div class="empty-state"><div class="empty-state-text">No prompts yet</div><div class="empty-state-sub">Click "New Prompt" to get started</div></div>'}
            </div>
        </div>
    `;
}

// ─── Prompts List ───────────────────────────────────────────────────────
async function renderPrompts(el) {
    const q = document.getElementById('global-search').value;
    const prompts = await api('/api/prompts' + (q ? '?search=' + encodeURIComponent(q) : ''));
    if (!prompts) return;
    state.prompts = prompts;

    el.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
            <h2 style="font-size:22px;">&#128221; My Prompts <span style="color:var(--text-muted);font-size:14px;">(${prompts.length})</span></h2>
            <div style="display:flex;gap:8px;">
                <select class="form-select" style="width:auto;" onchange="filterByCategory(this.value)">
                    <option value="all">All Categories</option>
                    <option value="general">General</option>
                    <option value="development">Development</option>
                    <option value="writing">Writing</option>
                    <option value="data">Data</option>
                    <option value="communication">Communication</option>
                </select>
            </div>
        </div>
        ${prompts.length ? prompts.map(p => `
            <div class="card" style="cursor:pointer;" onclick="editPrompt('${p.id}')">
                <div class="card-header">
                    <span class="card-title">${esc(p.name)}</span>
                    <div style="display:flex;gap:6px;">
                        <button class="btn btn-sm" onclick="event.stopPropagation();duplicatePrompt('${p.id}')" title="Duplicate">&#128464;</button>
                        <button class="btn btn-sm btn-danger" onclick="event.stopPropagation();deletePrompt('${p.id}')" title="Delete">&#128465;</button>
                    </div>
                </div>
                <div style="font-size:13px;color:var(--text-secondary);margin-bottom:8px;max-height:60px;overflow:hidden;">
                    ${esc(p.content.substring(0, 150))}${p.content.length > 150 ? '...' : ''}
                </div>
                <div class="prompt-item-meta">
                    <span class="tag tag-info">${p.category}</span>
                    <span class="card-meta">v${p.version}</span>
                    <span class="card-meta">${timeAgo(p.updated_at)}</span>
                    ${(p.tags || '[]') !== '[]' ? JSON.parse(p.tags || '[]').map(t => `<span class="tag">${esc(t)}</span>`).join('') : ''}
                </div>
            </div>
        `).join('') : `
            <div class="empty-state">
                <div class="empty-state-icon">&#128221;</div>
                <div class="empty-state-text">No prompts yet</div>
                <div class="empty-state-sub">Create your first prompt to get started</div>
                <button class="btn btn-primary" style="margin-top:16px;" onclick="showView('editor');loadEditor();">&#10010; Create Prompt</button>
            </div>
        `}
    `;
}

async function filterByCategory(cat) {
    const prompts = await api('/api/prompts?category=' + cat);
    if (!prompts) return;
    state.prompts = prompts;
    const container = document.getElementById('view-container');
    renderPrompts(container);
}

// ─── Templates ──────────────────────────────────────────────────────────
async function renderTemplates(el) {
    const templates = await api('/api/templates');
    if (!templates) return;

    el.innerHTML = `
        <h2 style="margin-bottom:20px;font-size:22px;">&#127912; Template Library <span style="color:var(--text-muted);font-size:14px;">(${templates.length})</span></h2>
        <div class="grid grid-2">
            ${templates.map(t => `
                <div class="card">
                    <div class="card-header">
                        <span class="card-title">${esc(t.name)}</span>
                        <span class="tag tag-info">${t.category}</span>
                    </div>
                    <div style="font-size:13px;color:var(--text-secondary);margin-bottom:12px;">${esc(t.description || '')}</div>
                    <div style="font-family:monospace;font-size:12px;background:var(--bg-tertiary);padding:12px;border-radius:var(--radius);max-height:120px;overflow:hidden;margin-bottom:12px;white-space:pre-wrap;">${esc(t.content.substring(0, 300))}</div>
                    <div style="display:flex;gap:8px;">
                        <button class="btn btn-sm btn-primary" onclick="useTemplate('${t.id}')">Use Template</button>
                        ${(t.tags || '[]') !== '[]' ? JSON.parse(t.tags || '[]').map(tag => `<span class="tag">${esc(tag)}</span>`).join('') : ''}
                    </div>
                </div>
            `).join('')}
        </div>
    `;
}

async function useTemplate(id) {
    const tpl = await api('/api/prompts/' + id);
    if (!tpl) return;
    state.currentPrompt = null;
    showView('editor');
    document.getElementById('editor-name').value = tpl.name + ' (Custom)';
    document.getElementById('editor-content').value = tpl.content;
    document.getElementById('editor-category').value = tpl.category;
    document.getElementById('editor-desc').value = tpl.description || '';
    updateEditorSidebar();
}

// ─── Editor ─────────────────────────────────────────────────────────────
function renderEditor(el) {
    el.innerHTML = `
        <div class="editor-layout">
            <div class="editor-main">
                <div style="display:flex;gap:8px;margin-bottom:12px;">
                    <input type="text" id="editor-name" class="form-input" placeholder="Prompt name..." style="flex:1;">
                    <select id="editor-category" class="form-select" style="width:140px;">
                        <option value="general">General</option>
                        <option value="development">Development</option>
                        <option value="writing">Writing</option>
                        <option value="data">Data</option>
                        <option value="communication">Communication</option>
                        <option value="creative">Creative</option>
                    </select>
                </div>
                <textarea id="editor-content" class="form-textarea" placeholder="Write your prompt here... Use {{variable}} for dynamic placeholders." style="flex:1;min-height:300px;" oninput="updateEditorSidebar()"></textarea>
                <div style="display:flex;gap:8px;margin-top:12px;">
                    <input type="text" id="editor-desc" class="form-input" placeholder="Description (optional)" style="flex:1;">
                    <input type="text" id="editor-tags" class="form-input" placeholder="Tags (comma separated)" style="width:200px;">
                </div>
                <div style="display:flex;gap:8px;margin-top:12px;">
                    <button class="btn btn-primary" onclick="savePrompt()">&#128190; Save</button>
                    <button class="btn" onclick="scoreCurrentPrompt()">&#127942; Score</button>
                    <button class="btn" onclick="previewPrompt()">&#128065; Preview</button>
                    <button class="btn" onclick="showView('prompts')">&#8592; Back</button>
                </div>
            </div>
            <div class="editor-sidebar" id="editor-sidebar">
                <div class="card">
                    <div class="card-title" style="margin-bottom:12px;">&#128269; Analysis</div>
                    <div id="editor-score">
                        <div style="color:var(--text-muted);font-size:13px;">Start typing to see analysis...</div>
                    </div>
                </div>
                <div class="card" id="variables-card" style="display:none;">
                    <div class="card-title" style="margin-bottom:12px;">&#128259; Variables</div>
                    <div id="editor-variables"></div>
                </div>
                <div class="card" id="versions-card" style="display:none;">
                    <div class="card-title" style="margin-bottom:12px;">&#128340; Version History</div>
                    <div id="editor-versions"></div>
                </div>
            </div>
        </div>
    `;
}

function loadEditor() {
    if (state.currentPrompt) {
        const p = state.currentPrompt;
        document.getElementById('editor-name').value = p.name;
        document.getElementById('editor-content').value = p.content;
        document.getElementById('editor-category').value = p.category;
        document.getElementById('editor-desc').value = p.description || '';
        document.getElementById('editor-tags').value = (p.tags || '[]') !== '[]' ? JSON.parse(p.tags || '[]').join(', ') : '';
        updateEditorSidebar();
        loadVersions(p.id);
    }
}

async function updateEditorSidebar() {
    const content = document.getElementById('editor-content').value;
    if (!content.trim()) return;

    const score = await api('/api/score?text=' + encodeURIComponent(content));
    if (!score) return;

    const scoreEl = document.getElementById('editor-score');
    const pct = score.total;
    const cls = pct >= 75 ? 'score-excellent' : pct >= 50 ? 'score-good' : pct >= 25 ? 'score-fair' : 'score-poor';
    scoreEl.innerHTML = `
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;">
            <div style="font-size:28px;font-weight:700;color:var(--${cls === 'score-excellent' ? 'success' : cls === 'score-good' ? 'info' : cls === 'score-fair' ? 'warning' : 'danger'});">${pct}</div>
            <div style="flex:1;">
                <div class="score-bar"><div class="score-fill ${cls}" style="width:${pct}%"></div></div>
            </div>
        </div>
        ${Object.entries(score.breakdown || {}).map(([k, v]) => `
            <div style="display:flex;justify-content:space-between;padding:4px 0;font-size:12px;">
                <span style="color:var(--text-secondary);text-transform:capitalize;">${k}</span>
                <span>${v}/25</span>
            </div>
        `).join('')}
    `;

    const vars = score.variables || [];
    const varsCard = document.getElementById('variables-card');
    const varsEl = document.getElementById('editor-variables');
    if (vars.length) {
        varsCard.style.display = 'block';
        varsEl.innerHTML = vars.map(v => `<span class="tag tag-success">${esc(v)}</span>`).join(' ');
    } else {
        varsCard.style.display = 'none';
    }
}

async function loadVersions(promptId) {
    const versions = await api('/api/prompts/' + promptId + '/versions');
    if (!versions || !versions.length) return;

    const card = document.getElementById('versions-card');
    const el = document.getElementById('editor-versions');
    card.style.display = 'block';
    el.innerHTML = versions.map(v => `
        <div class="version-item">
            <div style="display:flex;justify-content:space-between;">
                <span>v${v.version}</span>
                <span class="card-meta">${timeAgo(v.created_at)}</span>
            </div>
            <div style="color:var(--text-muted);margin-top:4px;">${esc(v.change_note || 'No note')}</div>
            <button class="btn btn-sm" style="margin-top:6px;" onclick="restoreVersion('${promptId}', ${v.version}, this)" title="Restore this version">&#128260; Restore</button>
        </div>
    `).join('');
}

async function savePrompt() {
    const name = document.getElementById('editor-name').value.trim();
    const content = document.getElementById('editor-content').value.trim();
    if (!name || !content) { showToast('Name and content are required', 'error'); return; }

    const tags = document.getElementById('editor-tags').value.split(',').map(t => t.trim()).filter(Boolean);
    const desc = document.getElementById('editor-desc').value.trim();
    const category = document.getElementById('editor-category').value;

    if (state.currentPrompt) {
        const result = await api('/api/prompts/' + state.currentPrompt.id, {
            method: 'PUT',
            body: { name, content, category, tags, description: desc }
        });
        if (result) {
            showToast('Prompt updated successfully! v' + result.version);
            state.currentPrompt = result;
            loadVersions(result.id);
        }
    } else {
        const result = await api('/api/prompts', {
            method: 'POST',
            body: { name, content, category, tags, description: desc }
        });
        if (result) {
            showToast('Prompt created successfully!');
            state.currentPrompt = result;
            loadVersions(result.id);
        }
    }
}

async function editPrompt(id) {
    const prompt = await api('/api/prompts/' + id);
    if (!prompt) return;
    state.currentPrompt = prompt;
    showView('editor');
    loadEditor();
}

async function duplicatePrompt(id) {
    const result = await api('/api/prompts/' + id + '/duplicate', { method: 'POST', body: {} });
    if (result) {
        showToast('Prompt duplicated!');
        renderView(state.currentView);
    }
}

async function deletePrompt(id) {
    if (!confirm('Delete this prompt? This cannot be undone.')) return;
    const result = await api('/api/prompts/' + id, { method: 'DELETE' });
    if (result) {
        showToast('Prompt deleted');
        renderView(state.currentView);
    }
}

async function restoreVersion(promptId, version, btn) {
    const versions = await api('/api/prompts/' + promptId + '/versions');
    if (!versions) return;
    const v = versions.find(ver => ver.version === version);
    if (!v) return;
    const result = await api('/api/prompts/' + promptId + '/versions/restore', {
        method: 'POST',
        body: { content: v.content, version: v.version }
    });
    if (result) {
        showToast('Restored to version ' + version);
        state.currentPrompt = result;
        document.getElementById('editor-content').value = result.content;
        loadVersions(promptId);
    }
}

async function scoreCurrentPrompt() {
    await updateEditorSidebar();
}

async function previewPrompt() {
    const content = document.getElementById('editor-content').value;
    let preview = content;
    const vars = content.match(/\{\{(\w+)\}\}/g) || [];
    for (const v of vars) {
        const name = v.replace(/[{}]/g, '');
        const val = prompt(`Enter value for ${name}:`, 'example');
        if (val !== null) preview = preview.replace(new RegExp(v.replace(/[{}]/g, '\\{\\{\\w+\\}\\}'), 'g'), val);
    }
    showModal('Preview', `<div style="white-space:pre-wrap;font-family:monospace;padding:16px;background:var(--bg-tertiary);border-radius:var(--radius);">${esc(preview)}</div>`);
}

// ─── A/B Testing ─────────────────────────────────────────────────────────
async function renderTesting(el) {
    const prompts = await api('/api/prompts');
    if (!prompts) return;

    el.innerHTML = `
        <h2 style="margin-bottom:20px;font-size:22px;">&#129489; A/B Testing</h2>
        <div class="card">
            <div class="form-group">
                <label class="form-label">Select Prompt to Test</label>
                <select id="test-prompt-select" class="form-select" onchange="loadTestPrompt()">
                    <option value="">-- Select a prompt --</option>
                    ${prompts.map(p => `<option value="${p.id}">${esc(p.name)} (v${p.version})</option>`).join('')}
                </select>
            </div>
        </div>
        <div id="test-area" style="display:none;">
            <div class="grid grid-2">
                <div class="card">
                    <div class="card-title" style="margin-bottom:12px;">&#128172; Test Input</div>
                    <div class="form-group">
                        <label class="form-label">Model Name</label>
                        <input type="text" id="test-model" class="form-input" placeholder="e.g., gpt-4, claude-3.5" value="manual-test">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Test Input</label>
                        <textarea id="test-input" class="form-textarea" placeholder="Enter test input text..." style="min-height:120px;"></textarea>
                    </div>
                    <div class="form-group">
                        <label class="form-label">Output</label>
                        <textarea id="test-output" class="form-textarea" placeholder="Paste the model output here..." style="min-height:120px;"></textarea>
                    </div>
                    <div style="display:flex;gap:8px;">
                        <div class="form-group" style="flex:1;">
                            <label class="form-label">Score (0-10)</label>
                            <input type="number" id="test-score" class="form-input" min="0" max="10" step="0.5" value="7">
                        </div>
                        <div class="form-group" style="flex:1;">
                            <label class="form-label">Tokens Used</label>
                            <input type="number" id="test-tokens" class="form-input" min="0" value="0">
                        </div>
                        <div class="form-group" style="flex:1;">
                            <label class="form-label">Latency (ms)</label>
                            <input type="number" id="test-latency" class="form-input" min="0" value="0">
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">Notes</label>
                        <input type="text" id="test-notes" class="form-input" placeholder="Optional notes...">
                    </div>
                    <button class="btn btn-primary" onclick="submitTestResult()">&#128640; Submit Test Result</button>
                </div>
                <div class="card">
                    <div class="card-title" style="margin-bottom:12px;">&#128200; Test History</div>
                    <div id="test-history">
                        <div class="empty-state"><div class="empty-state-sub">Select a prompt to see test history</div></div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

async function loadTestPrompt() {
    const id = document.getElementById('test-prompt-select').value;
    if (!id) return;
    document.getElementById('test-area').style.display = 'block';

    const results = await api('/api/prompts/' + id + '/tests');
    const historyEl = document.getElementById('test-history');
    if (!results || !results.length) {
        historyEl.innerHTML = '<div class="empty-state"><div class="empty-state-sub">No test results yet</div></div>';
        return;
    }

    historyEl.innerHTML = results.map(r => `
        <div class="version-item">
            <div style="display:flex;justify-content:space-between;">
                <span>${esc(r.model_name || 'Unknown')}</span>
                <span class="tag ${r.score >= 7 ? 'tag-success' : r.score >= 4 ? 'tag-warning' : 'tag-info'}">Score: ${r.score}/10</span>
            </div>
            <div style="color:var(--text-muted);margin-top:4px;">
                ${r.token_count ? r.token_count + ' tokens | ' : ''}${r.latency_ms ? r.latency_ms + 'ms | ' : ''}${timeAgo(r.created_at)}
            </div>
            ${r.notes ? `<div style="margin-top:4px;font-size:11px;">${esc(r.notes)}</div>` : ''}
        </div>
    `).join('');
}

async function submitTestResult() {
    const id = document.getElementById('test-prompt-select').value;
    if (!id) return;

    const result = await api('/api/prompts/' + id + '/test', {
        method: 'POST',
        body: {
            model_name: document.getElementById('test-model').value,
            input_text: document.getElementById('test-input').value,
            output_text: document.getElementById('test-output').value,
            score: parseFloat(document.getElementById('test-score').value) || 0,
            token_count: parseInt(document.getElementById('test-tokens').value) || 0,
            latency_ms: parseInt(document.getElementById('test-latency').value) || 0,
            notes: document.getElementById('test-notes').value
        }
    });
    if (result) {
        showToast('Test result recorded!');
        loadTestPrompt();
    }
}

// ─── Models ──────────────────────────────────────────────────────────────
async function renderModels(el) {
    const models = await api('/api/models');
    if (!models) return;

    el.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
            <h2 style="font-size:22px;">&#129302; Model Configurations</h2>
        </div>
        <div class="card" style="margin-bottom:20px;">
            <div class="card-title" style="margin-bottom:12px;">&#10010; Add Model</div>
            <div class="grid grid-2">
                <div class="form-group">
                    <label class="form-label">Name</label>
                    <input type="text" id="model-name" class="form-input" placeholder="e.g., GPT-4 Production">
                </div>
                <div class="form-group">
                    <label class="form-label">Provider</label>
                    <select id="model-provider" class="form-select">
                        <option value="openai">OpenAI</option>
                        <option value="anthropic">Anthropic</option>
                        <option value="google">Google AI</option>
                        <option value="ollama">Ollama (Local)</option>
                        <option value="custom">Custom</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label">Model ID</label>
                    <input type="text" id="model-id" class="form-input" placeholder="e.g., gpt-4, claude-3.5-sonnet">
                </div>
                <div class="form-group">
                    <label class="form-label">API Base URL</label>
                    <input type="text" id="model-base" class="form-input" placeholder="https://api.openai.com/v1">
                </div>
                <div class="form-group">
                    <label class="form-label">API Key</label>
                    <input type="password" id="model-key" class="form-input" placeholder="sk-...">
                </div>
                <div class="form-group">
                    <label class="form-label">Max Tokens</label>
                    <input type="number" id="model-max-tokens" class="form-input" value="4096">
                </div>
            </div>
            <div style="display:flex;gap:8px;margin-top:8px;">
                <label style="display:flex;align-items:center;gap:6px;font-size:13px;cursor:pointer;">
                    <input type="checkbox" id="model-default"> Set as default
                </label>
                <div style="flex:1;"></div>
                <button class="btn btn-primary" onclick="saveModel()">&#128190; Save Model</button>
            </div>
        </div>
        ${models.length ? `
            <div class="table-wrap"><table>
                <thead><tr><th>Name</th><th>Provider</th><th>Model ID</th><th>Max Tokens</th><th>Default</th><th>Actions</th></tr></thead>
                <tbody>
                    ${models.map(m => `
                        <tr>
                            <td>${esc(m.name)}</td>
                            <td><span class="tag tag-info">${m.provider}</span></td>
                            <td>${esc(m.model_id)}</td>
                            <td>${m.max_tokens}</td>
                            <td>${m.is_default ? '&#9989;' : ''}</td>
                            <td><button class="btn btn-sm btn-danger" onclick="deleteModel('${m.id}')">&#128465;</button></td>
                        </tr>
                    `).join('')}
                </tbody>
            </table></div>
        ` : '<div class="empty-state"><div class="empty-state-text">No models configured</div></div>'}
    `;
}

async function saveModel() {
    const result = await api('/api/models', {
        method: 'POST',
        body: {
            name: document.getElementById('model-name').value,
            provider: document.getElementById('model-provider').value,
            model_id: document.getElementById('model-id').value,
            api_base: document.getElementById('model-base').value,
            api_key: document.getElementById('model-key').value,
            max_tokens: parseInt(document.getElementById('model-max-tokens').value) || 4096,
            is_default: document.getElementById('model-default').checked ? 1 : 0
        }
    });
    if (result) {
        showToast('Model configuration saved!');
        renderModels(document.getElementById('view-container'));
    }
}

async function deleteModel(id) {
    if (!confirm('Delete this model configuration?')) return;
    await api('/api/models/' + id, { method: 'DELETE' });
    showToast('Model deleted');
    renderModels(document.getElementById('view-container'));
}

// ─── Import/Export ──────────────────────────────────────────────────────
function renderImportExport(el) {
    el.innerHTML = `
        <h2 style="margin-bottom:20px;font-size:22px;">&#128230; Import / Export</h2>
        <div class="grid grid-2">
            <div class="card">
                <div class="card-title" style="margin-bottom:12px;">&#128228; Export Prompts</div>
                <p style="font-size:13px;color:var(--text-secondary);margin-bottom:16px;">Download all your prompts as JSON or Markdown.</p>
                <div style="display:flex;gap:8px;">
                    <button class="btn btn-primary" onclick="exportPrompts('json')">&#128196; Export JSON</button>
                    <button class="btn" onclick="exportPrompts('markdown')">&#128209; Export Markdown</button>
                </div>
            </div>
            <div class="card">
                <div class="card-title" style="margin-bottom:12px;">&#128229; Import Prompts</div>
                <p style="font-size:13px;color:var(--text-secondary);margin-bottom:16px;">Import prompts from a JSON file or paste JSON data.</p>
                <div class="form-group">
                    <textarea id="import-data" class="form-textarea" placeholder='Paste JSON array of prompts here... [{"name": "...", "content": "..."}]' style="min-height:150px;"></textarea>
                </div>
                <div style="display:flex;gap:8px;">
                    <button class="btn btn-primary" onclick="importFromPaste()">&#128229; Import from Paste</button>
                    <label class="btn" style="cursor:pointer;">
                        &#128193; Import from File
                        <input type="file" accept=".json" style="display:none;" onchange="importFromFile(event)">
                    </label>
                </div>
            </div>
        </div>
    `;
}

async function exportPrompts(format) {
    const data = await api('/api/export?format=' + format);
    if (!data) return;
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'promptforge-export-' + new Date().toISOString().split('T')[0] + '.json';
    a.click();
    URL.revokeObjectURL(url);
    showToast('Prompts exported!');
}

async function importFromPaste() {
    const text = document.getElementById('import-data').value.trim();
    if (!text) { showToast('Please paste JSON data', 'error'); return; }
    try {
        const data = JSON.parse(text);
        const result = await api('/api/import', { method: 'POST', body: { data } });
        if (result) showToast('Imported ' + result.imported + ' prompts!');
    } catch (e) {
        showToast('Invalid JSON format', 'error');
    }
}

async function importFromFile(event) {
    const file = event.target.files[0];
    if (!file) return;
    const text = await file.text();
    try {
        const data = JSON.parse(text);
        const result = await api('/api/import', { method: 'POST', body: { data } });
        if (result) showToast('Imported ' + result.imported + ' prompts!');
    } catch (e) {
        showToast('Invalid JSON file', 'error');
    }
}

// ─── Modal ──────────────────────────────────────────────────────────────
function showModal(title, content) {
    document.getElementById('modal').innerHTML = `
        <div class="modal-header">
            <span class="modal-title">${title}</span>
            <button class="modal-close" onclick="closeModal()">&times;</button>
        </div>
        <div>${content}</div>
    `;
    document.getElementById('modal-overlay').classList.remove('hidden');
    document.getElementById('modal').classList.remove('hidden');
}

function closeModal() {
    document.getElementById('modal-overlay').classList.add('hidden');
    document.getElementById('modal').classList.add('hidden');
}

document.getElementById('modal-overlay').addEventListener('click', closeModal);

// ─── Toast ──────────────────────────────────────────────────────────────
function showToast(message, type = 'success') {
    const existing = document.querySelector('.toast');
    if (existing) existing.remove();
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.style.borderColor = type === 'error' ? 'var(--danger)' : 'var(--accent)';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

// ─── Utilities ──────────────────────────────────────────────────────────
function esc(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function timeAgo(dateStr) {
    if (!dateStr) return '';
    const now = new Date();
    const date = new Date(dateStr);
    const diff = Math.floor((now - date) / 1000);
    if (diff < 60) return 'just now';
    if (diff < 3600) return Math.floor(diff / 60) + 'm ago';
    if (diff < 86400) return Math.floor(diff / 3600) + 'h ago';
    if (diff < 604800) return Math.floor(diff / 86400) + 'd ago';
    return date.toLocaleDateString();
}

// ─── Search ──────────────────────────────────────────────────────────────
let searchTimeout;
document.getElementById('global-search').addEventListener('input', () => {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {
        if (state.currentView === 'prompts') {
            renderPrompts(document.getElementById('view-container'));
        }
    }, 300);
});

// ─── Init ────────────────────────────────────────────────────────────────
(async function init() {
    await renderDashboard(document.getElementById('view-container'));
    const stats = await api('/api/stats');
    if (stats) {
        document.getElementById('quick-stats').innerHTML =
            `<span>${stats.total_prompts}</span> prompts &middot; <span>${stats.total_templates}</span> templates`;
    }
})();
"""


# ─── CLI Entry Point ──────────────────────────────────────────────────────

def main():
    global db

    parser = argparse.ArgumentParser(
        description="PromptForge Studio — AI Prompt Intelligent Engineering Workbench",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m promptforge              Launch web UI
  python -m promptforge --port 9000  Custom port
  python -m promptforge --no-browser No auto-open
  python -m promptforge export --format json
  python -m promptforge import --file data.json
        """
    )
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Port (default: {DEFAULT_PORT})")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host (default: 127.0.0.1)")
    parser.add_argument("--no-browser", action="store_true", help="Don't auto-open browser")
    parser.add_argument("--db", type=str, default=None, help="Custom database path")

    subparsers = parser.add_subparsers(dest="command", help="CLI commands")

    # Export
    export_parser = subparsers.add_parser("export", help="Export prompts")
    export_parser.add_argument("--format", choices=["json", "markdown"], default="json")
    export_parser.add_argument("--output", "-o", type=str, default=None)
    export_parser.add_argument("--category", type=str, default=None)

    # Import
    import_parser = subparsers.add_parser("import", help="Import prompts")
    import_parser.add_argument("--file", "-f", type=str, required=True)
    import_parser.add_argument("--format", choices=["json"], default="json")

    args = parser.parse_args()

    db = Database(args.db)

    # Handle CLI commands
    if args.command == "export":
        content = db.export_prompts(format=args.format, category=args.category)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Exported to {args.output}")
        else:
            print(content)
        return

    if args.command == "import":
        with open(args.file, "r", encoding="utf-8") as f:
            data = json.load(f)
        count = db.import_prompts(data, format=args.format)
        print(f"Imported {count} prompts")
        return

    # Initialize built-in templates
    db.init_builtin_templates()

    # Launch web server
    server = HTTPServer((args.host, args.port), PromptForgeHandler)
    url = f"http://{args.host}:{args.port}"

    print(f"""
╔══════════════════════════════════════════════════╗
║        PromptForge Studio v{VERSION}                ║
║   AI Prompt Intelligent Engineering Workbench     ║
╠══════════════════════════════════════════════════╣
║  Server: {url:<40s} ║
║  Database: {db.db_path:<34s} ║
╚══════════════════════════════════════════════════╝
    """)

    if not args.no_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down PromptForge Studio...")
        server.server_close()


if __name__ == "__main__":
    main()
