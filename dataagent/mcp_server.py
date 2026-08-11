import sqlite3

from fastmcp import FastMCP

DB_PATH = "spotify.db"

mcp = FastMCP("SpotifySQL")


def get_schema() -> str:
    """
    Returns the complete schema of the SQLite database.
    """

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type='table';
        """
    )

    tables = cursor.fetchall()

    schema = ""

    for table in tables:
        table_name = table[0]
        schema += f"\nTable: {table_name}\n"

        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()

        for column in columns:
            schema += f"{column[1]} ({column[2]})\n"

    conn.close()

    return schema


@mcp.tool()
def execute_sql(sql_query: str) -> str:
    """
    Executes a SQLite SELECT query.
    """

    print("\n==========================")
    print("Generated SQL")
    print(sql_query)
    print("==========================")

    sql = sql_query.strip()

    if not sql.upper().startswith("SELECT"):
        return "Only SELECT queries are allowed."

    forbidden = [
        "DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE",
    ]

    for word in forbidden:
        if word in sql.upper():
            return f"Unsafe SQL blocked ({word})."

    if "LIMIT" not in sql.upper():
        sql += " LIMIT 20"

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()
        conn.close()

        print(f"Rows Returned: {len(rows)}")

        if not rows:
            return "No matching records found."

        results = [dict(zip(columns, row)) for row in rows]
        return str(results)

    except Exception as e:
        return f"SQL Error: {e}"


if __name__ == "__main__":
    mcp.run(transport="stdio")