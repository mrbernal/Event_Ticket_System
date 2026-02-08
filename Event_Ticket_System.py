"""Ticket sales Pipeline: create table, load CSV, and query popular tickets."""

import csv
import datetime as dt
from typing import Iterable, List, Tuple

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

"""Create the connection to the server"""

# Server name variable
SERVER_NAME = r'COLORMEPURPLE\MAGENTA_INSTANCE'

# Database name variable
DATABASE_NAME = 'Event_Ticket_System_DB'

# Define the driver info
DRIVERINFO = 'SQL+Server+Native+Client+11.0'

# Windows authentication connection string will connect to the database
server_connection_str = (
    f'mssql+pyodbc://{SERVER_NAME}/{DATABASE_NAME}?'
    f'driver={DRIVERINFO}&trusted_connection=yes'
)

# SQLAlchemy engine creation, test connection only
try:
    engine = create_engine(server_connection_str)
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        print("Database connection successful.")
except Exception as e:
    print(f"Database connection failed: {e}")

# Create a session for the database
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_db_connection():
    # Create a DB connection
    try:
        return engine.raw_connection()
    except Exception as error:
        print("Error while connecting to database for job tracker", error)
        return None



def create_sales_table(connection) -> None:
    # Define and create the sales table if it does not already exist
    ddl_statement = """
        IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = 'sales')
        BEGIN
            CREATE TABLE sales (
                ticket_id INT,
                trans_date INT,
                event_id INT,
                event_name VARCHAR(50),
                event_date DATE,
                event_type VARCHAR(10),
                event_city VARCHAR(20),
                customer_id INT,
                price DECIMAL(10, 2),
                num_tickets INT
            );
        END;
    """
    cursor = connection.cursor()
    cursor.execute(ddl_statement)
    connection.commit()
    cursor.close()


def _parse_event_date(value: str) -> dt.date:
    # Convert event_date string to a Python date
    return dt.datetime.strptime(value, "%Y-%m-%d").date()


def _parse_trans_date(value: str) -> int:
    # Convert trans_date string to an integer in YYYYMMDD format
    parsed = dt.datetime.strptime(value, "%Y-%m-%d").date()
    return int(parsed.strftime("%Y%m%d"))


def _read_csv_rows(file_path_csv: str) -> Iterable[Tuple]:
    # Read the CSV file without the header
    with open(file_path_csv, mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file)
        for row in reader:
            yield (
                int(row[0]),
                _parse_trans_date(row[1]),
                int(row[2]),
                row[3],
                _parse_event_date(row[4]),
                row[5],
                row[6],
                int(row[7]),
                float(row[8]),
                int(row[9]),
            )


def load_third_party(connection, file_path_csv: str) -> None:
    # Insert third-party ticket sales records into the sales table
    insert_statement = """
        INSERT INTO sales (
            ticket_id,
            trans_date,
            event_id,
            event_name,
            event_date,
            event_type,
            event_city,
            customer_id,
            price,
            num_tickets
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """
    cursor = connection.cursor()
    cursor.executemany(insert_statement, list(_read_csv_rows(file_path_csv)))
    connection.commit()
    cursor.close()


def query_popular_tickets(connection) -> List[Tuple]:
    # Query the top 3 events by tickets sold in the past month relative to latest date in the database
    sql_statement = """
        WITH latest AS (
            SELECT MAX(event_date) AS max_date
            FROM sales
        )
        SELECT TOP 3 s.event_name
        FROM sales s
        CROSS JOIN latest l
        WHERE s.event_date >= DATEADD(MONTH, -1, l.max_date)
          AND s.event_date <= l.max_date
        GROUP BY s.event_name
        ORDER BY SUM(s.num_tickets) DESC;
    """
    cursor = connection.cursor()
    cursor.execute(sql_statement)
    records = cursor.fetchall()
    cursor.close()
    return records


def display_popular_tickets(records: List[Tuple]) -> None:
    # Format and display the popular ticket results
    print("Here are the most popular tickets in the past month (relative to latest date):")
    for record in records:
        print(f"- {record[0]}")


def main() -> None:
    # Step 1: Connect to the database
    connection = get_db_connection()
    if connection is None:
        return

    try:
        # Step 2: Create the target table
        create_sales_table(connection)
        # Step 3: Load third-party CSV records
        load_third_party(connection, "third_party_sales_1.csv")
        # Step 4: Query popular tickets
        records = query_popular_tickets(connection)
        # Step 5: Display results
        display_popular_tickets(records)
    finally:
        # Step 6: Close the connection
        connection.close()


if __name__ == "__main__":
    main()