import sqlite3
import pandas as pd

df = pd.read_csv("spotify_songs.csv")

conn = sqlite3.connect("spotify.db")

df.to_sql(
    "songs",
    conn,
    if_exists="replace",
    index=False
)

conn.close()

print("Database created successfully.")