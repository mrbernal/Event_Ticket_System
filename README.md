# Event Ticket System - Mini Data Pipeline

## **Overview**
This project loads third-party ticket sales data from a CSV file into a SQL Server database, then queries the top 3 events by tickets sold in the past month relative to the most recent date in the database.

## **Prerequisites**
- Windows with SQL Server running (local or remote)
- Python 3.9+ installed
- ODBC Driver 11 for SQL Server (or update the driver in the script if different)

## **Files**
- `Event_Ticket_System.py` — pipeline script
- `third_party_sales_1.csv` — sample input data

## **Setup**
1. Install dependencies:
   - `pip install sqlalchemy pyodbc`
2. Open `Event_Ticket_System.py` and update these values:
   - `SERVER_NAME`
   - `DATABASE_NAME`
   - `DRIVERINFO` (if you use a different SQL Server ODBC driver)

## **Run**
From this folder, run:
- `py Event_Ticket_System.py`

## **Verify**
Successful run should show:
- `Database connection successful.`
- `Here are the most popular tickets in the past month (relative to latest date):`
- A list of up to 3 event names

If the list is empty, it means no records fall within the past-month window relative to the latest `event_date` in the table.
