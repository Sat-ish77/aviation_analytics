# this is like learning how to open and use our toy box
from azure.storage.blob import BlobServiceClient
import pandas as pd
import os
import sys

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import AZURE_STORAGE_CONNECTION_STRING

# connect to our toy box ( storage account)
# Connection string loaded from environment variables (.env file)
blob_service_client = BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING)

# function to list all our toys (files)
def list_all_files():
    # like looking at all toys in our box
    print(" All files in our storage: ")

    #look in each container
    for container in blob_service_client.list_containers():
        print(f"\n Container: {container.name}")

        #look at each file in the container
        container_client = blob_service_client.get_container_client(container.name)
        for blob in container_client.list_blobs():
            print(f"  - {blob.name} ({blob.size:,} bytes)")        

# function to download a file ( take a toy out and play)
def download_file(container_name, blob_name,local_file_name):
    ''' It is like taking a specific toy out of the box '''
    print (f" Downloading {blob_name}...")

    #get the specific toy 
    blob_client = blob_service_client.get_blob_client(
        container= container_name,
        blob= blob_name
    )

    # take it out of the box
    with open(local_file_name, "wb") as file:
        file.write(blob_client.download_blob().readall())

        print(f" downloaded to {local_file_name}")

# Function to upload a file (put a new toy in the box)
def upload_file(container_name, local_file_path, blob_name):
    """Like putting a new toy in our box"""
    print(f" Uploading {local_file_path}...")
    
    # Get ready to put toy in specific shelf
    blob_client = blob_service_client.get_blob_client(
        container=container_name, 
        blob=blob_name
    )
    
    # Put the toy in
    with open(local_file_path, "rb") as data:
        blob_client.upload_blob(data, overwrite=True)
    
    print(f" Uploaded as {blob_name}")

# Let's try our functions
if __name__ == "__main__":
    # 1. See all our files
    list_all_files()
    
    # 2. Download our aviation data
    download_file(
        "raw-data", 
        "aviation/crashes/2024-2025/aviation_accidents_2024_2025.csv",
        "downloaded_aviation.csv"
    )
    
    # 3. Read and show some data
    df = pd.read_csv("downloaded_aviation.csv")
    print(f"\n We have {len(df)} aviation accidents in our data")
    print(f" Columns: {', '.join(df.columns)}")
    print(f" Total fatalities: {df['fat'].sum()}")

    """ Here's what this magical piece of code does from start to finish: First, we import three essential
      tools - the BlobServiceClient which acts like a special telephone that can call your Azure cloud storage, 
      pandas which is like super-powered reading glasses that can understand spreadsheet data, and os which 
      helps Python talk to your computer's file system. Then we create a connection string, which is 
      essentially a secret password and address combination that tells our "telephone" how to reach your 
      specific storage account in Microsoft's cloud - think of it like a phone number plus a security code all 
      rolled into one. Using this connection string, we create a blob_service_client object, which is our
      active "phone call" to the cloud storage that stays connected throughout our program. Next, we define 
      three helper functions: list_all_files() which loops through every container (like toy box shelves) in 
      your storage and then loops through every file (blob) in each container to show you a complete inventory 
      of what you have stored; download_file() which takes three pieces of information (which shelf, which file,
      what to call it locally) and creates a grabber tool that reaches into your cloud storage, pulls down the 
      specified file, and saves it to your computer with whatever name you want; and upload_file() which works 
      in reverse by taking a file from your computer, creating an uploader tool, and pushing that file to a 
      specific location in your cloud storage with the ability to overwrite existing files. Finally, in the 
      execution section, the program runs list_all_files() to show you everything currently stored, 
      calls download_file() to specifically grab your aviation accidents CSV from the "raw-data" container's 
      nested folder structure and save it locally as "downloaded_aviation.csv", then uses pandas to read that 
      downloaded CSV file into a DataFrame (which is like a smart spreadsheet in computer memory), and finally
      analyzes the data by counting total accidents, listing all the column types, summing up total fatalities, 
      and displaying the first five rows - essentially giving you a complete round-trip demonstration of 
      connecting to cloud storage, inventorying files, downloading data, and performing basic analysis all in 
      one seamless workflow that transforms you from someone who has data sitting in the cloud to someone who 
      can programmatically access, retrieve, and analyze that data using Python code.

🎯 In simple terms: This code teaches your computer to call your cloud storage, look around, grab your airplane 
   data, and tell you interesting facts about it - like having a robot assistant that can fetch and analyze your
   files!"""