# Example 1 (BEFORE AGENTS.md): Inconsistent Coding Style & No Types/Docstrings
import sqlite3, json

def AddNote(T, c, tgs = []):
  db = sqlite3.connect("notes.db")
  cur = db.cursor()
  cur.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, title TEXT, content TEXT, tags TEXT)")
  x = json.dumps(tgs)
  cur.execute("INSERT INTO notes(title,content,tags) VALUES (?,?,?)", (T, c, x))
  db.commit()
  ID = cur.lastrowid
  db.close()
  return {"id": ID, "Title": T, "content": c, "TAGS": tgs}
