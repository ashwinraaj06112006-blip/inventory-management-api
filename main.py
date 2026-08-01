from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sqlite3

app = FastAPI(title="Motorq Interview Inventory API")

DB_FILE = "inventory.db"

def init_db():
    """Creates the SQLite database file and table on your disk automatically."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()

# Initialize the database table when your backend application starts up
init_db()

# Data Model for Request Validation
class Item(BaseModel):
    id: int
    name: str
    price: float
    quantity: int
    description: Optional[str] = None

@app.get("/")
def home():
    return {"message": "Motorq Inventory API connected to SQLite Database!"}

@app.get("/items", response_model=List[Item])
def get_all_items():
    """Fetches all inventory rows directly from the SQLite database file."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, quantity, description FROM items")
    rows = cursor.fetchall()
    conn.close()
    
    # Map the raw database tuple indexes correctly to match our Item model
    items = []
    for row in rows:
        items.append({
            "id": row[0],
            "name": row[1],
            "price": row[2],
            "quantity": row[3],
            "description": row[4]
        })
    return items

@app.post("/items", response_model=Item)
def create_item(item: Item):
    """Inserts a new item record permanently into your disk database."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Check if ID already exists in the SQLite table
    cursor.execute("SELECT id FROM items WHERE id = ?", (item.id,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Item with this ID already exists.")
    
    # Execute the insert statement to write data to disk
    cursor.execute(
        "INSERT INTO items (id, name, price, quantity, description) VALUES (?, ?, ?, ?, ?)",
        (item.id, item.name, item.price, item.quantity, item.description)
    )
    conn.commit()
    conn.close()
    return item
