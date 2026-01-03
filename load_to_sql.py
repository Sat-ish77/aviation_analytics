import pandas as pd
import pyodbc
from datetime import datetime
import re
import os

# Import configuration (credentials loaded from .env file)
from config import AZURE_SQL_CONNECTION_STRING

print(" Starting FIXED data loading process...")

# Read our aviation data (get toys from box)
CSV_FILE = os.path.join(os.path.dirname(__file__), 'aviation_accidents_2024_2025.csv')
df = pd.read_csv(CSV_FILE)
print(f" Loaded {len(df)} records from CSV")

# Clean up the data (fix broken toys before filing)
df['dmg'] = df['dmg'].str.strip()
print(" Cleaned damage codes")

# Parse aircraft manufacturer and model
def parse_aircraft_type(type_string):
    """Like reading the label on a toy to find brand and model"""
    if pd.isna(type_string):
        return "Unknown", "Unknown"
    
    parts = str(type_string).split(' ', 1)
    if len(parts) >= 2:
        return parts[0], parts[1]
    return str(type_string), "Unknown"

# Connection string loaded from environment variables
connection_string = AZURE_SQL_CONNECTION_STRING

try:
    # Connect to database
    conn = pyodbc.connect(connection_string)
    cursor = conn.cursor()
    print(" Connected to SQL Database!")
    
    # Step 1: Load unique aircraft types
    print("\n Loading aircraft types...")
    aircraft_types = {}
    
    for aircraft_type in df['type'].unique():
        if pd.notna(aircraft_type):
            manufacturer, model = parse_aircraft_type(aircraft_type)
            
            cursor.execute("""
                INSERT INTO aviation.aircraft_types (manufacturer, model, full_type_name)
                OUTPUT INSERTED.type_id
                VALUES (?, ?, ?)
            """, manufacturer, model, str(aircraft_type))
            
            type_id = cursor.fetchone()[0]
            aircraft_types[aircraft_type] = type_id
    
    print(f" Loaded {len(aircraft_types)} aircraft types")
    
    # Step 2: Load unique operators
    print("\n Loading operators...")
    operators = {}
    
    for operator in df['operator'].unique():
        if pd.notna(operator):
            operator_str = str(operator)
            
            # Guess operator type based on name
            if any(word in operator_str.lower() for word in ['air force', 'navy', 'military']):
                op_type = 'Military'
            elif any(word in operator_str.lower() for word in ['private', 'llc', 'inc']):
                op_type = 'Private'
            else:
                op_type = 'Commercial'
            
            cursor.execute("""
                INSERT INTO aviation.operators (operator_name, operator_type)
                OUTPUT INSERTED.operator_id
                VALUES (?, ?)
            """, operator_str, op_type)
            
            operator_id = cursor.fetchone()[0]
            operators[operator] = operator_id
    
    print(f" Loaded {len(operators)} operators")
    
    # Step 3: Load crash data (FIXED VERSION!)
    print("\n Loading crash records...")
    loaded = 0
    errors = 0
    
    for index, row in df.iterrows():
        try:
            # Convert date format
            crash_date = pd.to_datetime(row['acc_date']).strftime('%Y-%m-%d')
            
            # Get IDs from our lookups
            type_id = aircraft_types.get(row['type']) if pd.notna(row['type']) else None
            operator_id = operators.get(row['operator']) if pd.notna(row['operator']) else None
            
            # FIXED: Better handling of fatalities
            try:
                # Handle various formats: numbers, empty strings, NaN, etc.
                fat_value = row['fat']
                if pd.isna(fat_value) or str(fat_value).strip() == '':
                    fatalities = 0
                else:
                    # Convert to float first (handles "123.0"), then to int
                    fatalities = int(float(fat_value))
            except (ValueError, TypeError):
                fatalities = 0
                print(f"    Warning: Invalid fatalities value '{row['fat']}' in row {index}, using 0")
            
            # FIXED: Handle registration field
            registration = str(row['reg']) if pd.notna(row['reg']) else None
            
            # FIXED: Handle location field
            location = str(row['location']) if pd.notna(row['location']) else 'Unknown'
            
            # FIXED: Handle damage code
            damage_code = str(row['dmg']).strip() if pd.notna(row['dmg']) else 'unk'
            
            # Insert the crash record
            cursor.execute("""
                INSERT INTO aviation.crashes 
                (accident_date, type_id, registration, operator_id, fatalities, location, damage_code)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, crash_date, type_id, registration, operator_id, fatalities, location, damage_code)
            
            loaded += 1
            
            # Show progress every 20 records
            if loaded % 20 == 0:
                print(f"   Loaded {loaded} crashes...")
                
        except Exception as row_error:
            errors += 1
            print(f"    Error processing row {index}: {row_error}")
            print(f"      Row data: {dict(row)}")
            
            # If too many errors, stop
            if errors > 10:
                print("   Too many errors, stopping...")
                break
            continue
    
    # Save all changes
    conn.commit()
    print(f" Successfully loaded {loaded} crash records!")
    print(f" Errors encountered: {errors}")
    
    # Step 4: Generate statistics
    print("\n Generating statistics...")
    
    cursor.execute("""
        INSERT INTO aviation.crash_statistics 
        (stat_date, total_crashes, total_fatalities, worst_crash_location)
        SELECT 
            CAST(GETDATE() AS DATE),
            COUNT(*),
            SUM(fatalities),
            (SELECT TOP 1 location FROM aviation.crashes ORDER BY fatalities DESC)
        FROM aviation.crashes
    """)
    
    conn.commit()
    print(" Statistics generated!")
    
    # Final summary
    print("\n" + "=" * 60)
    print(" DATA LOADING COMPLETE!")
    print("=" * 60)
    print(f" Aircraft Types: {len(aircraft_types)}")
    print(f" Operators: {len(operators)}")  
    print(f" Crashes Loaded: {loaded}")
    print(f" Errors: {errors}")
    print(f" Success Rate: {(loaded/(loaded+errors)*100):.1f}%")
    
except Exception as e:
    print(f" Major Error: {e}")
    print(" Check your connection string and data")
    
finally:
    if 'conn' in locals():
        conn.close()
        print("\n Database connection closed")

print("\n Script execution complete!")