import pandas as pd
import sqlite3
from datetime import datetime
import os

class Dataset:
    def __init__(self, db_path='aviator_data.db'):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.create_table()

    def create_table(self):
        query = """
        CREATE TABLE IF NOT EXISTS multipliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            multiplier REAL
        )
        """
        self.conn.execute(query)
        self.conn.commit()

    def add_entry(self, multiplier):
        timestamp = datetime.now().isoformat()
        self.conn.execute("INSERT INTO multipliers (timestamp, multiplier) VALUES (?, ?)", (timestamp, multiplier))
        self.conn.commit()

    def get_data(self):
        df = pd.read_sql_query("SELECT * FROM multipliers ORDER BY timestamp", self.conn)
        return df

    def save_to_csv(self, path='data.csv'):
        df = self.get_data()
        df.to_csv(path, index=False)

    def load_from_csv(self, path='data.csv'):
        if os.path.exists(path):
            df = pd.read_csv(path)
            df.to_sql('multipliers', self.conn, if_exists='replace', index=False)