import sqlite3

def make_store():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, gift_note TEXT)")
    return db

def save(db, gift_note):
    return db.execute("INSERT INTO orders (gift_note) VALUES (?)", (gift_note,)).lastrowid

def get(db, order_id):
    row = db.execute("SELECT gift_note FROM orders WHERE id = ?", (order_id,)).fetchone()
    return {"id": order_id, "gift_note": row[0]}
