import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from langchain_core.messages import messages_from_dict, messages_to_dict


class SessionConflictError(Exception):
    pass


class SessionStore:
    def __init__(self, path: Path):
        self.path = path

    def initialize(self):
        with closing(sqlite3.connect(self.path)) as conn, conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS session_messages (
                    session_id TEXT NOT NULL,
                    module INTEGER NOT NULL,
                    messages TEXT NOT NULL,
                    PRIMARY KEY (session_id, module)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS session_documents (
                    session_id TEXT PRIMARY KEY,
                    revision TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    content BLOB NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS session_conversations (
                    session_id TEXT NOT NULL,
                    module INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (session_id, module)
                )
            """)
            now = datetime.now().isoformat(timespec="microseconds")
            rows = conn.execute("""
                SELECT m.session_id, m.module, m.messages
                FROM session_messages m
                LEFT JOIN session_conversations c
                    ON c.session_id = m.session_id AND c.module = m.module
                WHERE c.session_id IS NULL
            """).fetchall()
            for session_id, module, content in rows:
                messages = messages_from_dict(json.loads(content))
                title = next(
                    (message.content for message in messages
                     if message.type == "human" and isinstance(message.content, str)),
                    "Conversation",
                )
                conn.execute(
                    "INSERT OR IGNORE INTO session_conversations VALUES (?, ?, ?, ?, ?)",
                    (session_id, module, title[:60], now, now),
                )
            conn.execute("""
                INSERT OR IGNORE INTO session_conversations
                    (session_id, module, title, created_at, updated_at)
                SELECT session_id, 2, 'PDF: ' || filename, ?, ?
                FROM session_documents
            """, (now, now))

    def list_conversations(self, module):
        with closing(sqlite3.connect(self.path)) as conn, conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT session_id AS thread_id, title, created_at, updated_at
                FROM session_conversations
                WHERE module = ?
                ORDER BY updated_at DESC, rowid DESC
            """, (module,)).fetchall()
        return [dict(row) for row in rows]

    def get_messages(self, session_id, module):
        with closing(sqlite3.connect(self.path)) as conn, conn:
            row = conn.execute(
                "SELECT messages FROM session_messages WHERE session_id = ? AND module = ?",
                (session_id, module),
            ).fetchone()
        return messages_from_dict(json.loads(row[0])) if row else []

    def save_messages(self, session_id, module, messages, previous_messages, document_revision=None):
        content = json.dumps(messages_to_dict(messages), ensure_ascii=False)
        previous = json.dumps(messages_to_dict(previous_messages), ensure_ascii=False)
        with closing(sqlite3.connect(self.path)) as conn, conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT messages FROM session_messages WHERE session_id = ? AND module = ?",
                (session_id, module),
            ).fetchone()
            if (row[0] if row else "[]") != previous:
                raise SessionConflictError("Conversation changed. Please retry your message.")
            if document_revision is not None:
                row = conn.execute(
                    "SELECT revision FROM session_documents WHERE session_id = ?", (session_id,)
                ).fetchone()
                if row is None or row[0] != document_revision:
                    raise SessionConflictError("PDF changed. Please retry your message.")
            conn.execute("""
                INSERT INTO session_messages (session_id, module, messages)
                VALUES (?, ?, ?)
                ON CONFLICT(session_id, module) DO UPDATE SET messages = excluded.messages
            """, (session_id, module, content))
            title = next(
                (message.content for message in messages
                 if message.type == "human" and isinstance(message.content, str)),
                "Conversation",
            )
            now = datetime.now().isoformat(timespec="microseconds")
            conn.execute("""
                INSERT INTO session_conversations (session_id, module, title, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_id, module) DO UPDATE SET updated_at = excluded.updated_at
            """, (session_id, module, title[:60], now, now))

    def get_document(self, session_id):
        with closing(sqlite3.connect(self.path)) as conn, conn:
            return conn.execute(
                "SELECT revision, filename, content FROM session_documents WHERE session_id = ?",
                (session_id,),
            ).fetchone()

    def get_document_filename(self, session_id):
        with closing(sqlite3.connect(self.path)) as conn, conn:
            row = conn.execute(
                "SELECT filename FROM session_documents WHERE session_id = ?", (session_id,)
            ).fetchone()
        return row[0] if row else None

    def replace_document(self, session_id, revision, filename, content):
        with closing(sqlite3.connect(self.path)) as conn, conn:
            conn.execute("""
                INSERT INTO session_documents (session_id, revision, filename, content)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    revision = excluded.revision,
                    filename = excluded.filename,
                    content = excluded.content
            """, (session_id, revision, filename, content))
            conn.execute(
                "DELETE FROM session_messages WHERE session_id = ? AND module = 2",
                (session_id,),
            )
            now = datetime.now().isoformat(timespec="microseconds")
            conn.execute("""
                INSERT INTO session_conversations (session_id, module, title, created_at, updated_at)
                VALUES (?, 2, ?, ?, ?)
                ON CONFLICT(session_id, module) DO UPDATE SET
                    title = excluded.title, updated_at = excluded.updated_at
            """, (session_id, f"PDF: {filename}"[:60], now, now))
