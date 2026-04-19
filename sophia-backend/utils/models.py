import sqlite3
import json
from datetime import datetime
from typing import List, Dict

def init_db():
    """Initialize SQLite database"""
    conn = sqlite3.connect('sophia.db')
    cursor = conn.cursor()
    
    # Conversations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            title TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id TEXT,
            sender TEXT,
            content TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id) REFERENCES conversations (id)
        )
    ''')
    
    # Learning memory
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS learning_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT,
            context TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            confidence REAL DEFAULT 1.0
        )
    ''')
    
    # Contacts (mock data)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT
        )
    ''')
    
    # Insert mock contacts
    mock_contacts = [
        ("Rahul Sharma", "+91-9876543210", "rahul@example.com"),
        ("Priya Singh", "+91-9876543211", "priya@example.com"),
        ("Amit Kumar", "+91-9876543212", "amit@example.com")
    ]
    
    cursor.executemany("INSERT OR IGNORE INTO contacts (name, phone, email) VALUES (?, ?, ?)", mock_contacts)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized")

def get_db_connection():
    conn = sqlite3.connect('sophia.db')
    conn.row_factory = sqlite3.Row
    return conn