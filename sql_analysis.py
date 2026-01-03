# This connects our Python toys to our SQL filing cabinet!
import pandas as pd
import pyodbc
import matplotlib.pyplot as plt
import seaborn as sns

# Import configuration (credentials loaded from .env file)
from config import AZURE_SQL_CONNECTION_STRING

# Connection string loaded from environment variables
conn_str = AZURE_SQL_CONNECTION_STRING

# Function to run queries easily
def run_query(query):
    """Like asking our filing cabinet a question and getting an answer"""
    with pyodbc.connect(conn_str) as conn:
        return pd.read_sql(query, conn)

# 1. Get monthly trends
print("Fetching monthly crash trends...")
monthly_trends = run_query("""
    SELECT 
        FORMAT(accident_date, 'yyyy-MM') as month,
        COUNT(*) as crashes,
        SUM(fatalities) as fatalities
    FROM aviation.crashes
    GROUP BY FORMAT(accident_date, 'yyyy-MM')
    ORDER BY month
""")

print(f"Found {len(monthly_trends)} months of data")
print(monthly_trends.head())

# 2. Create visualizations
plt.figure(figsize=(12, 6))

# Subplot 1: Crashes over time
plt.subplot(2, 1, 1)
plt.plot(monthly_trends['month'], monthly_trends['crashes'], 'b-o', label='Crashes')
plt.xticks(rotation=45)
plt.title('Aviation Crashes by Month')
plt.ylabel('Number of Crashes')
plt.legend()
plt.grid(True, alpha=0.3)

# Subplot 2: Fatalities over time
plt.subplot(2, 1, 2)
plt.bar(monthly_trends['month'], monthly_trends['fatalities'], color='red', alpha=0.7)
plt.xticks(rotation=45)
plt.title('Aviation Fatalities by Month')
plt.ylabel('Number of Fatalities')
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('monthly_trends.png', dpi=300, bbox_inches='tight')
plt.show()
print(" Saved visualization: monthly_trends.png")

# 3. Analyze operator safety
print("\n Analyzing operator safety...")
operator_safety = run_query("""
    SELECT TOP 10
        o.operator_name,
        COUNT(*) as total_crashes,
        SUM(c.fatalities) as total_fatalities,
        CAST(100.0 * SUM(CASE WHEN c.fatalities > 0 THEN 1 ELSE 0 END) / COUNT(*) as DECIMAL(5,2)) as fatal_crash_rate
    FROM aviation.crashes c
        JOIN aviation.operators o ON c.operator_id = o.operator_id
    GROUP BY o.operator_name
    HAVING COUNT(*) >= 2
    ORDER BY total_crashes DESC
""")

print("\nTop 10 Operators by Crash Count:")
print(operator_safety.to_string())

# 4. Aircraft type analysis
print("\n Analyzing aircraft types...")
aircraft_analysis = run_query("""
    SELECT 
        at.manufacturer,
        COUNT(*) as crash_count,
        SUM(c.fatalities) as total_fatalities
    FROM aviation.crashes c
        JOIN aviation.aircraft_types at ON c.type_id = at.type_id
    GROUP BY at.manufacturer
    HAVING COUNT(*) >= 2
    ORDER BY crash_count DESC
""")

# Create manufacturer visualization
plt.figure(figsize=(10, 6))
top_manufacturers = aircraft_analysis.head(10)
plt.barh(top_manufacturers['manufacturer'], top_manufacturers['crash_count'])
plt.xlabel('Number of Crashes')
plt.title('Top 10 Aircraft Manufacturers by Crash Count')
plt.tight_layout()
plt.savefig('manufacturer_crashes.png', dpi=300, bbox_inches='tight')
plt.show()
print(" Saved visualization: manufacturer_crashes.png")

# 5. Generate summary report
print("\n Generating summary report...")
summary = run_query("""
    SELECT 
        COUNT(*) as total_crashes,
        SUM(fatalities) as total_fatalities,
        AVG(CAST(fatalities as FLOAT)) as avg_fatalities_per_crash,
        COUNT(DISTINCT operator_id) as unique_operators,
        COUNT(DISTINCT type_id) as unique_aircraft_types
    FROM aviation.crashes
""")

print("\n AVIATION SAFETY DATABASE SUMMARY")
print("=" * 40)
for col in summary.columns:
    print(f"{col}: {summary[col].iloc[0]:,.0f}")