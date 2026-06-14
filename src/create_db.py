import sqlite3
import os

os.makedirs("database", exist_ok=True)
conn = sqlite3.connect("database/financial_data.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS revenue (
    company TEXT,
    year INTEGER,
    quarter TEXT,
    revenue_billion REAL,
    product_category TEXT
)
""")

data = [
    ("Microsoft", 2023, "Q1", 52.7,  "Cloud"),
    ("Microsoft", 2023, "Q2", 56.2,  "Cloud"),
    ("Microsoft", 2023, "Q3", 52.9,  "Cloud"),
    ("Microsoft", 2023, "Q4", 56.5,  "Cloud"),
    ("Microsoft", 2022, "Q1", 49.4,  "Cloud"),
    ("Microsoft", 2022, "Q2", 51.7,  "Cloud"),
    ("Microsoft", 2022, "Q3", 49.4,  "Cloud"),
    ("Microsoft", 2022, "Q4", 51.9,  "Cloud"),
    ("Microsoft", 2021, "Q1", 41.7,  "Cloud"),
    ("Microsoft", 2021, "Q2", 46.2,  "Cloud"),
    ("Microsoft", 2021, "Q3", 41.7,  "Cloud"),
    ("Microsoft", 2021, "Q4", 46.2,  "Cloud"),
    ("Microsoft", 2020, "Q1", 38.0,  "Software"),
    ("Microsoft", 2020, "Q2", 35.0,  "Software"),
    ("Microsoft", 2019, "Q1", 30.1,  "Software"),
    ("Microsoft", 2019, "Q2", 32.5,  "Software"),
]

cursor.executemany("INSERT INTO revenue VALUES (?,?,?,?,?)", data)
conn.commit()
conn.close()
print("✅ Microsoft database created successfully!")