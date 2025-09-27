import pyodbc
from datetime import datetime

# --- Connection Details ---
# NOTE: Using Trusted_Connection=yes means you connect with your current Windows login.
server = r'LAPTOP-KOQN8K3Q'
database = 'ASMGGAI'

# --- 1. Establish Connection ---
try:
    cnxn = pyodbc.connect(
        f'DRIVER={{ODBC Driver 17 for SQL Server}};'
        f'SERVER={server};DATABASE={database};Trusted_Connection=yes;'
    )
    cursor = cnxn.cursor()
    print(f"Successfully connected to database: {database} on server: {server}\n")

except pyodbc.Error as ex:
    sqlstate = ex.args[0]
    print(f"Error connecting to the database: {sqlstate}")
    # Exit if connection fails
    exit()

# --- 2. SQL Query to Execute ---
# This query joins the Assets and Users tables to list all 'Deployed' assets
# and the name of the user who owns them.
sql_query = """
SELECT
    A.AssetName,
    A.Type AS AssetType,
    A.Status AS AssetStatus,
    U.Name AS OwnerName
FROM
    dbo.Assets AS A
JOIN
    dbo.Users AS U ON A.OwnerID = U.UserID
WHERE
    A.Status = 'Deployed'
ORDER BY
    U.Name, A.AssetName
"""

# --- 3. Execute and Process Results ---
try:
    cursor.execute(sql_query)

    # Print a nicely formatted header
    print(f"{'Asset Name':<25}{'Type':<15}{'Status':<15}{'Owner Name':<20}")
    print("-" * 75)

    # Fetch all rows and iterate
    results = cursor.fetchall()

    if not results:
        print("No deployed assets found.")
    else:
        for asset_name, asset_type, asset_status, owner_name in results:
            print(f"{asset_name:<25}{asset_type:<15}{asset_status:<15}{owner_name:<20}")

except pyodbc.ProgrammingError as pe:
    print(f"\nSQL Query Error: {pe}")

# --- 4. Clean Up and Close Connections ---
finally:
    if 'cursor' in locals() and cursor:
        cursor.close()
    if 'cnxn' in locals() and cnxn:
        cnxn.close()
        print("\nConnection closed.")