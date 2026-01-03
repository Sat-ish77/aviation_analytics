"""
Aviation Analytics Project - Configuration
==========================================
This module loads credentials from environment variables.
NEVER hardcode credentials in this file!

Usage:
    from config import AZURE_SQL_CONNECTION_STRING, AZURE_STORAGE_CONNECTION_STRING
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================
# AZURE SQL DATABASE CONFIGURATION
# ============================================
AZURE_SQL_SERVER = os.getenv('AZURE_SQL_SERVER', 'your-server.database.windows.net')
AZURE_SQL_DATABASE = os.getenv('AZURE_SQL_DATABASE', 'your-database')
AZURE_SQL_USERNAME = os.getenv('AZURE_SQL_USERNAME', 'your-username')
AZURE_SQL_PASSWORD = os.getenv('AZURE_SQL_PASSWORD', '')

# Build the connection string
AZURE_SQL_CONNECTION_STRING = (
    f'DRIVER={{ODBC Driver 18 for SQL Server}};'
    f'SERVER={AZURE_SQL_SERVER};'
    f'DATABASE={AZURE_SQL_DATABASE};'
    f'UID={AZURE_SQL_USERNAME};'
    f'PWD={AZURE_SQL_PASSWORD};'
    f'TrustServerCertificate=yes;'
)

# ============================================
# AZURE STORAGE CONFIGURATION
# ============================================
AZURE_STORAGE_ACCOUNT_NAME = os.getenv('AZURE_STORAGE_ACCOUNT_NAME', 'your-storage-account')
AZURE_STORAGE_ACCOUNT_KEY = os.getenv('AZURE_STORAGE_ACCOUNT_KEY', '')

# Build the connection string
AZURE_STORAGE_CONNECTION_STRING = os.getenv(
    'AZURE_STORAGE_CONNECTION_STRING',
    f'DefaultEndpointsProtocol=https;'
    f'AccountName={AZURE_STORAGE_ACCOUNT_NAME};'
    f'AccountKey={AZURE_STORAGE_ACCOUNT_KEY};'
    f'EndpointSuffix=core.windows.net'
)

# ============================================
# FILE PATHS
# ============================================
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.getenv('DATA_DIR', PROJECT_DIR)
OUTPUT_DIR = os.getenv('OUTPUT_DIR', PROJECT_DIR)
MDB_FILE_PATH = os.getenv('MDB_FILE_PATH', os.path.join(PROJECT_DIR, 'avall.mdb'))

# ============================================
# VALIDATION
# ============================================
def validate_config():
    """Check if required configuration is set"""
    missing = []
    
    if AZURE_SQL_PASSWORD == '':
        missing.append('AZURE_SQL_PASSWORD')
    if AZURE_STORAGE_ACCOUNT_KEY == '':
        missing.append('AZURE_STORAGE_ACCOUNT_KEY')
    
    if missing:
        print("⚠️  WARNING: Missing environment variables:")
        for var in missing:
            print(f"   - {var}")
        print("\n   Please set them in your .env file or environment.")
        print("   See env.example.txt for reference.")
        return False
    
    return True


# Run validation on import (optional - comment out if not needed)
if __name__ == "__main__":
    print("Testing configuration...")
    if validate_config():
        print("✅ All required configuration is set!")
        print(f"\n   SQL Server: {AZURE_SQL_SERVER}")
        print(f"   SQL Database: {AZURE_SQL_DATABASE}")
        print(f"   Storage Account: {AZURE_STORAGE_ACCOUNT_NAME}")
    else:
        print("❌ Configuration incomplete!")

