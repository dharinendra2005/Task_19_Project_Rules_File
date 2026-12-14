# Example 2 (BEFORE AGENTS.md): Missing Validation & Silent/Bare Exception Handling
import sqlite3

def get_and_update_note(note_id, new_title):
    try:
        conn = sqlite3.connect("notes.db")
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        # No validation for blank new_title, negative note_id, or missing row (row is None)
        conn.execute("UPDATE notes SET title = ? WHERE id = ?", (new_title, note_id))
        conn.commit()
        return row[1]  # Raises TypeError if row is None, swallowed below!
    except:
        # Bare except silently hides database errors, TypeErrors, and missing records!
        return None
