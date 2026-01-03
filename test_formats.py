# so basically, what we are trying to do over here is compare the dofferemt files format like the csv,json and parquet.

import pandas as pd 
import json
import random
import numpy as np


#Reading our airplane data ( for example: think it as of opening our toy box)
# also imagine each row is one toy plane

df = pd.read_csv(r"C:\Users\Dipendra\Desktop\aviation_accidents_2024_2025.csv")



#check the first five plane we got
print("Our first 5 planes: ")
print(df.head())

# save it as different formats ( imagine like organizing toys in different way)


# 1. CSV- like a list on a paper
# positive aspect:  simple, and everyone can read
# negative aspect: takes a lot of space, slow for the big data
 
df.head(10).to_csv('sample_aviation.csv', index= False)
print (" created csv file (simple list)")


#2.  JSON- like describing each toy in detail 
# positive aspect: flexible and can have nested info 
#negative aspect: takes even more space then CSV 

df.head(10).to_json('sample_aviation.json', orient= 'records', index=2)
print(" created JSON file (detailed descriptions)")


#3.  Parquet- like a compressed toy box with labels
# positive aspect: super small size, super fast and keeps the data type
# negative aspect: Need special tool to open

df.head(10).to_parquet('sample_aviation.parquet', engine='pyarrow')
print(" Created parquet file (compressed and oragnized)")

#show the file size (which toy box is the smallest ?)
import os
print("\n File Sizes: ")
print(f"CSV: {os.path.getsize('sample_aviation.csv'):,} bytes")
print(f"JSON: {os.path.getsize('sample_aviation.json'):,} bytes")
print(f"Parquet: {os.path.getsize('sample_aviation.parquet'):,} bytes")

'''
Observation:
 Parquet looks bigger here because the dataset is small.
 Parquet stores extra metadata and structure info, which is great for large files,
 but adds overhead for small files. Let's test that next.
'''



# 🧪 PART 2: Testing with large dummy dataset (10,000 rows)
# ----------------------------------------------------------------------------------------------------------

# Generate large dummy dataset
num_rows = 10000
airlines = ['Delta', 'United', 'American Airlines', 'Southwest', 'Spirit', 'JetBlue']
locations = ['Dallas', 'Chicago', 'New York', 'Atlanta', 'Los Angeles', 'Denver']
causes = ['Pilot Error', 'Mechanical Failure', 'Weather', 'Bird Strike', 'ATC Error', 'Unknown']

df_big = pd.DataFrame({
    'Accident_ID': range(1, num_rows + 1),
    'Airline': [random.choice(airlines) for _ in range(num_rows)],
    'Location': [random.choice(locations) for _ in range(num_rows)],
    'Date': pd.date_range(start='2024-01-01', periods=num_rows, freq='H'),
    'Fatalities': np.random.poisson(lam=2, size=num_rows),
    'Injuries': np.random.randint(0, 50, size=num_rows),
    'Cause': [random.choice(causes) for _ in range(num_rows)],
})

# Save to all formats
df_big.to_csv('sample_aviation_big.csv', index=False)
df_big.to_json('sample_aviation_big.json', orient='records')
df_big.to_parquet('sample_aviation_big.parquet', engine='pyarrow')

print("\n✅ Created CSV, JSON, and Parquet files for LARGE dataset.")

# Check sizes
print("\n File Sizes for LARGE dataset (10,000 rows):")
print(f"CSV: {os.path.getsize('sample_aviation_big.csv'):,} bytes")
print(f"JSON: {os.path.getsize('sample_aviation_big.json'):,} bytes")
print(f"Parquet: {os.path.getsize('sample_aviation_big.parquet'):,} bytes")

''' 
 Observation:
 Now you will see that Parquet is much smaller and faster.
 That is why we use Parquet for big data projects like this one!
'''

