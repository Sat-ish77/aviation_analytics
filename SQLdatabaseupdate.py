import pandas as pd
import pyodbc
from datetime import datetime

# Import configuration (credentials loaded from .env file)
from config import AZURE_SQL_CONNECTION_STRING

print(" AVIATION SQL DATABASE UPDATE SCRIPT - FIXED")
print("=" * 50)

# Configuration
CSV_FILE = 'aviation_DATABRICKS_READY.csv'  # Your 38k record file
CONNECTION_STRING = AZURE_SQL_CONNECTION_STRING

def load_aviation_data_to_sql():
    """Load 38k aviation records to SQL database"""
    
    try:
        # 1. Read the CSV file
        print(f"\n📖 Reading {CSV_FILE}...")
        df = pd.read_csv(CSV_FILE)
        print(f"✅ Loaded {len(df):,} records from CSV")
        
        # 2. Connect to SQL
        print("\n🔌 Connecting to Azure SQL Database...")
        conn = pyodbc.connect(CONNECTION_STRING)
        cursor = conn.cursor()
        print("✅ Connected successfully")
        
        # 3. Get existing damage codes from the database
        print("\n🔍 Getting existing damage codes...")
        cursor.execute("SELECT damage_code FROM aviation.damage_types")
        existing_damage_codes = set(row[0].lower() for row in cursor.fetchall())
        print(f"✅ Found {len(existing_damage_codes)} existing damage codes: {list(existing_damage_codes)}")
        
        # 4. Create backup of current data (safety first!)
        print("\n💾 Creating backup of current data...")
        cursor.execute("""
            IF EXISTS (SELECT * FROM sys.tables WHERE name = 'crashes_backup')
                DROP TABLE aviation.crashes_backup;
            
            SELECT * INTO aviation.crashes_backup 
            FROM aviation.crashes;
        """)
        cursor.execute("SELECT COUNT(*) FROM aviation.crashes_backup")
        backup_count = cursor.fetchone()[0]
        print(f"✅ Backed up {backup_count} existing records")
        
        # 5. Clear existing data
        print("\n🧹 Clearing existing data...")
        cursor.execute("ALTER TABLE aviation.crashes NOCHECK CONSTRAINT ALL")
        cursor.execute("DELETE FROM aviation.crashes")
        cursor.execute("DELETE FROM aviation.operators")
        cursor.execute("DELETE FROM aviation.aircraft_types")
        cursor.execute("ALTER TABLE aviation.crashes CHECK CONSTRAINT ALL")
        
        # Reset identity columns
        cursor.execute("DBCC CHECKIDENT ('aviation.crashes', RESEED, 0)")
        cursor.execute("DBCC CHECKIDENT ('aviation.operators', RESEED, 0)")
        cursor.execute("DBCC CHECKIDENT ('aviation.aircraft_types', RESEED, 0)")
        conn.commit()
        print("✅ Cleared old data")
        
        # 6. Add any missing damage codes to the damage_types table
        print("\n🔧 Processing damage codes...")
        csv_damage_codes = df['dmg'].dropna().str.strip().str.lower().unique()
        missing_codes = []
        
        # Map long codes to shorter acceptable codes
        code_mapping = {
            'substantial': 'sub',
            'unknown': 'unk', 
            'write-off': 'w/o',
            'minor': 'min',
            'destroyed': 'des',
            'major': 'maj',
            'repairable': 'rep'
        }
        
        for code in csv_damage_codes:
            if code and code not in existing_damage_codes:
                # Use mapped shorter code if available
                short_code = code_mapping.get(code, code[:10])  # Truncate to 10 chars max
                if short_code not in existing_damage_codes:
                    missing_codes.append((code, short_code))
        
        if missing_codes:
            print(f"➕ Adding {len(missing_codes)} new damage codes:")
            for original_code, short_code in missing_codes:
                # Map code to description and severity
                description_map = {
                    'w/o': ('Written Off', 5),
                    'unk': ('Unknown', 1),
                    'sub': ('Substantial', 4),
                    'min': ('Minor', 2),
                    'maj': ('Major', 4),
                    'des': ('Destroyed', 5),
                    'rep': ('Repairable', 3)
                }
                
                desc, severity = description_map.get(short_code, (f'Damage: {original_code}', 3))
                
                try:
                    cursor.execute("""
                        INSERT INTO aviation.damage_types (damage_code, damage_description, severity_level)
                        VALUES (?, ?, ?)
                    """, short_code, desc, severity)
                    print(f"  ✅ Added: '{original_code}' → '{short_code}' ({desc})")
                except Exception as e:
                    print(f"  ⚠️ Could not add damage code '{short_code}': {e}")
            conn.commit()
        else:
            print("✅ All damage codes already exist")
        
        # Update existing_damage_codes to include newly added ones
        cursor.execute("SELECT damage_code FROM aviation.damage_types")
        existing_damage_codes = set(row[0].lower() for row in cursor.fetchall())
        
        # 7. Process and insert aircraft types
        print("\n✈️ Processing aircraft types...")
        aircraft_types = {}
        unique_types = df['type'].dropna().unique()
        
        for aircraft_type in unique_types:
            # Parse manufacturer and model
            parts = str(aircraft_type).split(' ', 1)
            manufacturer = parts[0] if len(parts) > 0 else 'Unknown'
            model = parts[1] if len(parts) > 1 else 'Unknown'
            
            cursor.execute("""
                INSERT INTO aviation.aircraft_types (manufacturer, model, full_type_name)
                OUTPUT INSERTED.type_id
                VALUES (?, ?, ?)
            """, manufacturer, model, aircraft_type)
            
            type_id = cursor.fetchone()[0]
            aircraft_types[aircraft_type] = type_id
        
        print(f"✅ Loaded {len(aircraft_types)} aircraft types")
        
        # 8. Process and insert operators
        print("\n🏢 Processing operators...")
        operators = {}
        unique_operators = df['operator'].dropna().unique()
        
        for operator in unique_operators:
            # Determine operator type
            op_lower = str(operator).lower()
            if 'air force' in op_lower or 'military' in op_lower or 'navy' in op_lower:
                op_type = 'Military'
            elif 'private' in op_lower:
                op_type = 'Private'
            else:
                op_type = 'Commercial'
            
            cursor.execute("""
                INSERT INTO aviation.operators (operator_name, operator_type)
                OUTPUT INSERTED.operator_id
                VALUES (?, ?)
            """, operator, op_type)
            
            operator_id = cursor.fetchone()[0]
            operators[operator] = operator_id
        
        print(f"✅ Loaded {len(operators)} operators")
        
        # 9. Insert crash records with proper damage code handling
        print("\n💥 Loading crash records...")
        loaded = 0
        errors = 0
        
        for idx, row in df.iterrows():
            try:
                # Parse date (handle different formats)
                try:
                    accident_date = pd.to_datetime(row['acc_date']).strftime('%Y-%m-%d')
                except:
                    accident_date = '1900-01-01'  # Default for bad dates
                
                # Get IDs
                type_id = aircraft_types.get(row.get('type')) if pd.notna(row.get('type')) else None
                operator_id = operators.get(row.get('operator')) if pd.notna(row.get('operator')) else None
                
                # Get other fields
                registration = row.get('reg', 'Unknown')[:20]  # Limit to 20 chars
                fatalities = int(row.get('fat', 0)) if pd.notna(row.get('fat')) else 0
                location = str(row.get('location', 'Unknown'))[:500]  # Limit to 500 chars
                
                # Clean damage code and ensure it exists
                damage_code = str(row.get('dmg', 'unk')).strip().lower()[:10]
                
                # Map long codes to shorter ones
                code_mapping = {
                    'substantial': 'sub',
                    'unknown': 'unk', 
                    'write-off': 'w/o',
                    'minor': 'min',
                    'destroyed': 'des',
                    'major': 'maj',
                    'repairable': 'rep'
                }
                damage_code = code_mapping.get(damage_code, damage_code)
                
                # Ensure code exists, default to 'unk' if not
                if damage_code not in existing_damage_codes:
                    damage_code = 'unk'
                
                cursor.execute("""
                    INSERT INTO aviation.crashes 
                    (accident_date, type_id, registration, operator_id, fatalities, location, damage_code)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, accident_date, type_id, registration, operator_id, fatalities, location, damage_code)
                
                loaded += 1
                
                # Progress update
                if loaded % 1000 == 0:
                    print(f"  Loaded {loaded:,} records...")
                    conn.commit()  # Commit in batches
                    
            except Exception as e:
                errors += 1
                if errors < 5:  # Show first few errors
                    print(f"  ⚠️ Error on row {idx}: {str(e)}")
        
        # Final commit
        conn.commit()
        print(f"✅ Successfully loaded {loaded:,} crash records!")
        if errors > 0:
            print(f"⚠️ {errors} records had errors and were skipped")
        
        # 10. Verify the load
        print("\n🔍 Verifying data load...")
        cursor.execute("SELECT COUNT(*) FROM aviation.crashes")
        final_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT MIN(accident_date), MAX(accident_date) FROM aviation.crashes")
        date_range = cursor.fetchone()
        
        cursor.execute("SELECT SUM(fatalities) FROM aviation.crashes")
        total_fatalities = cursor.fetchone()[0]
        
        print(f"\n📊 FINAL STATISTICS:")
        print(f"  Total crashes: {final_count:,}")
        print(f"  Date range: {date_range[0]} to {date_range[1]}")
        print(f"  Total fatalities: {total_fatalities:,}")
        
        # 11. Update statistics table
        cursor.execute("""
            DELETE FROM aviation.crash_statistics;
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
        
        print("\n✅ DATABASE UPDATE COMPLETE!")
        print(f"Your SQL database now has {final_count:,} aviation records!")
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\n💡 Troubleshooting:")
        print("1. Check your CSV file path")
        print("2. Verify ODBC Driver 17 is installed")
        print("3. Check your SQL credentials")
        print("4. Ensure your IP is whitelisted in Azure")
        
        # Rollback if possible
        if 'conn' in locals():
            print("\n⏮️ Attempting rollback...")
            cursor.execute("""
                IF EXISTS (SELECT * FROM sys.tables WHERE name = 'crashes_backup')
                BEGIN
                    DELETE FROM aviation.crashes;
                    INSERT INTO aviation.crashes SELECT * FROM aviation.crashes_backup;
                    DROP TABLE aviation.crashes_backup;
                END
            """)
            conn.commit()
            print("✅ Rolled back to original data")
    
    finally:
        if 'conn' in locals():
            conn.close()
            print("\n👋 Database connection closed")

# Run the update
if __name__ == "__main__":
    response = input("\n⚠️ This will replace all data in your SQL database. Continue? (yes/no): ")
    if response.lower() == 'yes':
        load_aviation_data_to_sql()
    else:
        print("❌ Update cancelled")