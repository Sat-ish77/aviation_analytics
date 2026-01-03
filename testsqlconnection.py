import pyodbc
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get credentials from environment
server_name = os.getenv('AZURE_SQL_SERVER', '')
database = os.getenv('AZURE_SQL_DATABASE', 'aviation-analytics-db')
username = os.getenv('AZURE_SQL_USERNAME', 'aviationadmin')
password = os.getenv('AZURE_SQL_PASSWORD', '')

if not server_name:
    server_name = input("Enter your SQL Server name from Azure Portal (e.g., aviation-sql-server-001.database.windows.net): ")

# Try different connection string formats
connection_strings = [
    # Format 1: With TCP prefix
    f"DRIVER={{ODBC Driver 18 for SQL Server}};SERVER=tcp:{server_name},1433;DATABASE={database};UID={username};PWD={password};Encrypt=yes;TrustServerCertificate=yes;Connection Timeout=30;",
    
    # Format 2: Without TCP
    f"DRIVER={{ODBC Driver 18 for SQL Server}};SERVER={server_name};DATABASE={database};UID={username};PWD={password};TrustServerCertificate=yes;",
    
    # Format 3: With port
    f"DRIVER={{ODBC Driver 18 for SQL Server}};SERVER={server_name},1433;DATABASE={database};UID={username};PWD={password};TrustServerCertificate=yes;"
]

for i, conn_str in enumerate(connection_strings):
    print(f"\nTrying connection format {i+1}...")
    try:
        conn = pyodbc.connect(conn_str)
        print("✅ SUCCESS! Connection established!")
        print(f"Working connection string:\n{conn_str}")
        
        # Test query
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM aviation.crashes")
        count = cursor.fetchone()[0]
        print(f"Current records in database: {count}")
        
        conn.close()
        break
    except Exception as e:
        print(f"❌ Failed: {str(e)[:100]}...")

print("\nIf all failed, check:")
print("1. Is your SQL Server name correct?")
print("2. Is your firewall configured in Azure?")
print("3. Are the credentials correct?")