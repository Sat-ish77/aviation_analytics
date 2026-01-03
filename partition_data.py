# This is like organizing our toy planes into different drawers!
import pandas as pd
from azure.storage.blob import BlobServiceClient
from datetime import datetime
import io

# Import configuration (credentials loaded from .env file)
from config import AZURE_STORAGE_CONNECTION_STRING

# Connect to toy box (Azure Blob Storage)
blob_service_client = BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING)

# Read our aviation data
df = pd.read_csv('aviation_accidents_2024_2025.csv')

# Convert date column to proper date format
# Like putting a proper date sticker on each toy
df['acc_date'] = pd.to_datetime(df['acc_date'])

# Add year and month columns (like color coding our toys)
df['year'] = df['acc_date'].dt.year
df['month'] = df['acc_date'].dt.month
df['severity'] = df['dmg']  # damage type is like severity

print(" Partitioning Strategy:")
print(f"Years: {df['year'].unique()}")
print(f"Months: {df['month'].unique()}")
print(f"Severity types: {df['severity'].unique()}")

# Function to upload partitioned data
def upload_partitioned_data(df, container_name="processed-data"):
    """Like putting toys in organized drawers"""
    
    # Group by year and month (like sorting toys by color and size)
    for (year, month), group in df.groupby(['year', 'month']):
        # Create path like: year=2024/month=7/data.parquet
        blob_name = f"aviation/partitioned/year={year}/month={month}/accidents.parquet"
        
        # Convert to parquet (compressed toy box)
        parquet_buffer = io.BytesIO()
        group.to_parquet(parquet_buffer, engine='pyarrow', index=False)
        parquet_buffer.seek(0)
        
        # Upload to Azure
        blob_client = blob_service_client.get_blob_client(
            container=container_name,
            blob=blob_name
        )
        blob_client.upload_blob(parquet_buffer, overwrite=True)
        
        print(f"✅ Uploaded {len(group)} accidents to {blob_name}")

# Upload our partitioned data
upload_partitioned_data(df)

# Also create partitions by severity
for severity, group in df.groupby('severity'):
    blob_name = f"aviation/by-severity/severity={severity}/accidents.parquet"
    
    parquet_buffer = io.BytesIO()
    group.to_parquet(parquet_buffer, engine='pyarrow', index=False)
    parquet_buffer.seek(0)
    
    blob_client = blob_service_client.get_blob_client(
        container="processed-data",
        blob=blob_name
    )
    blob_client.upload_blob(parquet_buffer, overwrite=True)
    
    print(f" Uploaded {len(group)} {severity} accidents")


    # Explaination of Code: 
    """ This code is essentially building an intelligent filing system for our aviation accident data by first 
    establishing a secure connection to our Azure cloud storage account using our unique connection string 
    (which acts like a digital key and address), then reading our local CSV file containing all 167 aviation 
    accidents into a pandas DataFrame (a smart spreadsheet in computer memory), converting the accident dates 
    from text strings into proper datetime objects so the computer can understand and work with dates 
    mathematically, and then adding new columns for year, month, and severity by extracting the year and month 
    from each accident date and copying the damage information to create logical grouping categories. The heart 
    of the code lies in the upload_partitioned_data() function which takes our single large dataset and 
    intelligently splits it into smaller, organized chunks by grouping accidents that happened in the same year 
    and month together (like putting all our January 2024 toy planes in one drawer and all our February 2024 
    planes in another drawer), converts each of these grouped chunks into the highly efficient Parquet file 
    format (which compresses the data like a vacuum-sealed bag while maintaining all the information), stores 
    each compressed group temporarily in computer memory using BytesIO (like holding the vacuum-sealed bag in
    our hands), then uploads each group to a very specific, organized folder structure in our Azure 
    "processed-data" container following the pattern "aviation/partitioned/year=XXXX/month=XX/accidents.parquet" 
    so that later when we want to find accidents from a specific time period, we can go directly to that folder 
    instead of searching through all 167 records. Additionally, the code creates a second organizational system 
    by grouping accidents by their severity level (destroyed, substantial, minor, etc.) and storing these in 
    separate folders under "aviation/by-severity/severity=XXXX/accidents.parquet", effectively creating two
    different ways to quickly find and analyze our data - either by when accidents happened or by how severe 
    they were, which is exactly how enterprise data lakes are structured at major companies to enable 
    lightning-fast queries and analysis."""