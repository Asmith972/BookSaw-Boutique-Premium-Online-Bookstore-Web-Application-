"""
Booksaw Boutique Script: list_tables.py
Auxiliary script or logic module.
"""
import sqlite3
conn = sqlite3.connect('booksaw.db')
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print(cursor.fetchall())
conn.close()
