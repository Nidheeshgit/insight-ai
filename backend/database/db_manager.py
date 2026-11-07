
import duckdb
import pandas as pd

class DatabaseManager:

    def __init__(self):
        self.connection = duckdb.connect("data_analyst.db")

    # Register uploaded DataFrame as a SQL table
    def register_dataframe(self, df, table_name="sales"):
        self.connection.register("temp_df", df)

        self.connection.execute(
            f"""
            CREATE OR REPLACE TABLE {table_name} AS
            SELECT * FROM temp_df
            """
        )

        self.connection.unregister("temp_df")

    # Execute SQL query
    def execute_query(self, query):
        try:
            result = self.connection.execute(query).df()
            return result

        except Exception as e:
            raise ValueError(f"SQL execution failed: {e}")

    # Get table information
    def get_tables(self):
        return self.connection.execute(
            "SHOW TABLES"
        ).df()

    # Close database
    def close(self):
        self.connection.close()


if __name__ == "__main__":

    db = DatabaseManager()

    df = pd.DataFrame({
        "Region": ["South", "North", "West", "South", "West"],
        "Revenue": [50000, 20000, 60000, 15000, 30000]
    })

    db.register_dataframe(df)

    result = db.execute_query("""
        SELECT
            Region,
            SUM(Revenue) AS total_revenue
        FROM sales
        GROUP BY Region
        ORDER BY total_revenue DESC
    """)

    print(result)

    db.close()
