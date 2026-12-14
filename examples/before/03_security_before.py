# Example 3 (BEFORE AGENTS.md): SQL Injection & Path Traversal Vulnerabilities
import os
import sqlite3

def search_notes_unsafe(user_query):
    conn = sqlite3.connect("notes.db")
    # VULNERABILITY 1 (SQL Injection): f-string interpolation allows arbitrary SQL!
    sql = f"SELECT id, title, content FROM notes WHERE title LIKE '%{user_query}%'"
    return conn.execute(sql).fetchall()

def export_note_unsafe(export_dir, user_filename, body):
    # VULNERABILITY 2 (Path Traversal): os.path.join lets '../../outside.md' escape!
    path = os.path.join(export_dir, user_filename)
    with open(path, "w") as f:
        f.write(body)
    return path
