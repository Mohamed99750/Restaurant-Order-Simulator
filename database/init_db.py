#!/usr/bin/env python3
"""
Initialize the FoodDash database with schema and sample data.
"""

import sqlite3
import os
from pathlib import Path

def init_database():
    """Initialize the database with schema and sample data."""
    db_path = Path(__file__).parent / "fooddash.db"
    schema_path = Path(__file__).parent / "schema.sql"
    
    # Remove existing database if it exists
    if db_path.exists():
        os.remove(db_path)
    
    # Create new database and execute schema
    conn = sqlite3.connect(db_path)
    
    with open(schema_path, 'r') as f:
        schema_sql = f.read()
    
    conn.executescript(schema_sql)
    conn.commit()
    conn.close()
    
    print(f"Database initialized successfully at {db_path}")

if __name__ == "__main__":
    init_database()