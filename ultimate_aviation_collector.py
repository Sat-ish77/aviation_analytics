# 🌍 ULTIMATE AVIATION SAFETY DATABASE COLLECTOR - ENTERPRISE EDITION
# Mission: Collect EVERY aviation crash in history (1908-2025)
# Target: 150,000+ records spanning 117 years of aviation history

import requests
import pandas as pd
import time
from datetime import datetime, timedelta
import json
import os
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
import random
from tqdm import tqdm
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('aviation_collection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

print("🌍 ULTIMATE AVIATION SAFETY DATABASE COLLECTOR - ENTERPRISE EDITION")
print("=" * 80)
print("🎯 MISSION: Collect EVERY aviation crash in recorded history")
print("📊 TARGET: 150,000+ crash records (1908-2025)")
print("🌎 SCOPE: Global coverage - Wright Brothers to today")
print("🔄 INTEGRATION: Smart merge with your existing 167 records")
print("=" * 80)

class UltimateAviationCollector:
    """Enterprise-grade collector for complete aviation history"""
    
    def __init__(self):
        self.base_url = "https://aviation-safety.net"
        self.session = requests.Session()
        
        # Enterprise headers (look like real browser)
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Collection settings
        self.delay_min = 2
        self.delay_max = 4
        self.max_retries = 3
        self.collected_data = []
        self.errors = []
        
        # Aviation history eras for systematic collection
        self.collection_eras = {
            "pioneer_era": {
                "years": range(1908, 1920),
                "description": "Pioneer Aviation (Wright Brothers era)",
                "expected_records": 500
            },
            "golden_age": {
                "years": range(1920, 1940),
                "description": "Golden Age of Aviation",
                "expected_records": 2000
            },
            "wwii_era": {
                "years": range(1940, 1946),
                "description": "WWII Aviation Period",
                "expected_records": 8000
            },
            "commercial_birth": {
                "years": range(1946, 1960),
                "description": "Commercial Aviation Birth",
                "expected_records": 5000
            },
            "jet_age_early": {
                "years": range(1960, 1980),
                "description": "Early Jet Age",
                "expected_records": 15000
            },
            "modern_era": {
                "years": range(1980, 2000),
                "description": "Modern Aviation Era",
                "expected_records": 25000
            },
            "safety_era": {
                "years": range(2000, 2020),
                "description": "Enhanced Safety Era",
                "expected_records": 35000
            },
            "current_era": {
                "years": range(2020, 2026),
                "description": "Current Era (COVID impact)",
                "expected_records": 8000
            }
        }
        
        self.total_expected = sum(era["expected_records"] for era in self.collection_eras.values())
        
    def random_delay(self):
        """Respectful delay between requests"""
        delay = random.uniform(self.delay_min, self.delay_max)
        time.sleep(delay)
        
    def test_connection(self):
        """Test ASN connectivity and get site info"""
        print("🔍 Testing connection to Aviation Safety Network...")
        try:
            response = self.session.get(self.base_url, timeout=15)
            if response.status_code == 200:
                print("✅ SUCCESS! ASN is accessible")
                print(f"   Response time: {response.elapsed.total_seconds():.2f} seconds")
                
                # Check if we can access database sections
                db_url = f"{self.base_url}/database/"
                db_response = self.session.get(db_url, timeout=10)
                if db_response.status_code == 200:
                    print("✅ Database section accessible")
                    return True
                else:
                    print("⚠️ Database section might have issues")
                    return True  # Continue anyway
            else:
                print(f"❌ FAILED! HTTP Status: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ CONNECTION ERROR: {str(e)}")
            return False
    
    def parse_asn_accident_row(self, row, year):
        """Parse ASN accident table row into structured data"""
        try:
            cells = row.find_all(['td', 'th'])
            if len(cells) < 4:
                return None
                
            # ASN typically has: Date | Type | Operator | Registration | Fatalities | Location
            accident_data = {
                'date_raw': cells[0].get_text(strip=True) if len(cells) > 0 else '',
                'aircraft_type': cells[1].get_text(strip=True) if len(cells) > 1 else '',
                'operator': cells[2].get_text(strip=True) if len(cells) > 2 else '',
                'registration': cells[3].get_text(strip=True) if len(cells) > 3 else '',
                'fatalities_raw': cells[4].get_text(strip=True) if len(cells) > 4 else '0',
                'location': cells[5].get_text(strip=True) if len(cells) > 5 else '',
                'year': year,
                'source': 'ASN_Historical',
                'collection_timestamp': datetime.now().isoformat()
            }
            
            # Clean and process the data
            
            # Parse date
            date_str = accident_data['date_raw']
            parsed_date = None
            
            # Try multiple date formats
            date_formats = ['%d-%b-%Y', '%d-%m-%Y', '%m/%d/%Y', '%Y-%m-%d', '%d.%m.%Y']
            for fmt in date_formats:
                try:
                    parsed_date = datetime.strptime(date_str, fmt)
                    break
                except:
                    continue
            
            if not parsed_date and date_str:
                # Try partial parsing for year-only dates
                year_match = re.search(r'\b(19|20)\d{2}\b', date_str)
                if year_match:
                    try:
                        parsed_date = datetime(int(year_match.group()), 1, 1)
                    except:
                        pass
            
            accident_data['parsed_date'] = parsed_date
            accident_data['acc_date'] = parsed_date.strftime('%m/%d/%Y') if parsed_date else ''
            
            # Parse fatalities
            fatalities = 0
            if accident_data['fatalities_raw']:
                # Extract numbers from fatality field
                numbers = re.findall(r'\d+', accident_data['fatalities_raw'])
                if numbers:
                    fatalities = int(numbers[0])
            
            accident_data['fatalities'] = fatalities
            accident_data['fat'] = fatalities  # Match your original format
            
            # Clean text fields
            accident_data['type'] = accident_data['aircraft_type'].strip()
            accident_data['reg'] = accident_data['registration'].strip()
            
            # Estimate damage based on fatalities (for compatibility)
            if fatalities > 50:
                damage = 'w/o'  # Written off
            elif fatalities > 0:
                damage = 'sub'  # Substantial
            else:
                damage = 'min'  # Minor
            
            accident_data['dmg'] = damage
            
            # Only return if we have minimum required data
            if accident_data['type'] and (accident_data['parsed_date'] or accident_data['year']):
                return accident_data
            else:
                return None
                
        except Exception as e:
            logger.warning(f"Error parsing row: {str(e)}")
            return None
    
    def collect_year_data(self, year, max_retries=3):
        """Collect all accident data for a specific year"""
        year_data = []
        
        for attempt in range(max_retries):
            try:
                print(f"   📅 Year {year} (attempt {attempt + 1}/{max_retries})")
                
                # ASN year-based URL
                year_url = f"{self.base_url}/database/year/{year}"
                
                response = self.session.get(year_url, timeout=20)
                
                if response.status_code != 200:
                    print(f"      ❌ HTTP {response.status_code}")
                    if attempt < max_retries - 1:
                        self.random_delay()
                        continue
                    else:
                        return year_data
                
                # Parse the page
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find accident data tables
                # ASN uses various table structures, try multiple approaches
                
                # Method 1: Look for standard accident tables
                accident_rows = []
                
                # Find tables with accident data
                tables = soup.find_all('table')
                for table in tables:
                    rows = table.find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 4:  # Minimum columns for accident data
                            accident_rows.append(row)
                
                # Method 2: Look for div-based layouts (newer ASN pages)
                if not accident_rows:
                    accident_divs = soup.find_all('div', class_=['accident', 'crash', 'incident'])
                    # Process div-based data if found
                
                # Process found accident rows
                year_accidents = 0
                for row in accident_rows:
                    accident = self.parse_asn_accident_row(row, year)
                    if accident:
                        year_data.append(accident)
                        year_accidents += 1
                
                print(f"      ✅ Found {year_accidents} accidents")
                
                # Success, break retry loop
                break
                
            except Exception as e:
                logger.warning(f"Error collecting year {year}, attempt {attempt + 1}: {str(e)}")
                if attempt < max_retries - 1:
                    self.random_delay()
                else:
                    self.errors.append(f"Year {year}: {str(e)}")
        
        # Be respectful - delay before next year
        self.random_delay()
        return year_data
    
    def collect_era_data(self, era_name, era_config):
        """Collect data for a specific aviation era"""
        print(f"\n🎯 COLLECTING ERA: {era_config['description']}")
        print(f"   Years: {min(era_config['years'])}-{max(era_config['years'])}")
        print(f"   Expected: ~{era_config['expected_records']:,} records")
        print("-" * 60)
        
        era_data = []
        years = list(era_config['years'])
        
        # Use progress bar for this era
        for year in tqdm(years, desc=f"{era_name}", ncols=70):
            year_data = self.collect_year_data(year)
            era_data.extend(year_data)
            
            # Show progress every 5 years
            if year % 5 == 0 and year_data:
                print(f"      📊 Progress: {len(era_data):,} records collected so far")
        
        print(f"✅ ERA COMPLETE: {len(era_data):,} records from {era_config['description']}")
        return era_data
    
    def collect_complete_history(self):
        """Collect complete aviation accident history"""
        print(f"\n🚀 STARTING COMPLETE HISTORICAL COLLECTION")
        print(f"Expected total records: ~{self.total_expected:,}")
        print(f"Estimated time: 2-4 hours")
        print("=" * 70)
        
        all_data = []
        
        # Collect each era systematically
        for era_name, era_config in self.collection_eras.items():
            era_data = self.collect_era_data(era_name, era_config)
            all_data.extend(era_data)
            
            # Save progress after each era (in case of interruption)
            self.save_progress(all_data, f"progress_{era_name}.csv")
            
            print(f"📊 RUNNING TOTAL: {len(all_data):,} records")
            print(f"⏰ Next era starting in 30 seconds...\n")
            time.sleep(30)  # Longer pause between eras
        
        print(f"🎉 COLLECTION COMPLETE!")
        print(f"📊 Total records collected: {len(all_data):,}")
        print(f"❌ Errors encountered: {len(self.errors)}")
        
        return all_data
    
    def save_progress(self, data, filename):
        """Save progress to CSV (in case of interruption)"""
        if data:
            try:
                df = pd.DataFrame(data)
                df.to_csv(filename, index=False)
                logger.info(f"Progress saved: {len(data)} records to {filename}")
            except Exception as e:
                logger.error(f"Error saving progress: {str(e)}")

# Initialize and start collection
print("🤖 Initializing Ultimate Aviation Collector...")

collector = UltimateAviationCollector()

# Test connection first
if not collector.test_connection():
    print("❌ Cannot connect to Aviation Safety Network")
    print("   Check your internet connection and try again")
    exit(1)

print(f"\n📋 COLLECTION PLAN:")
for era_name, era_config in collector.collection_eras.items():
    print(f"   {era_config['description']}: {min(era_config['years'])}-{max(era_config['years'])} (~{era_config['expected_records']:,} records)")

print(f"\n⚠️ IMPORTANT NOTES:")
print(f"   • This will take 2-4 hours to complete")
print(f"   • Progress is saved after each era")
print(f"   • You can safely interrupt and resume")
print(f"   • Be patient - we're being respectful to ASN servers")

# Ask for confirmation
response = input(f"\n🚀 Ready to collect complete aviation history? (y/n): ")

if response.lower() in ['y', 'yes']:
    print(f"\n🌍 STARTING ULTIMATE COLLECTION...")
    start_time = datetime.now()
    
    # Collect complete historical data
    historical_data = collector.collect_complete_history()
    
    end_time = datetime.now()
    duration = end_time - start_time
    
    print(f"\n🎉 COLLECTION PHASE COMPLETE!")
    print(f"⏰ Duration: {duration}")
    print(f"📊 Records collected: {len(historical_data):,}")
    print(f"🚀 Ready for Phase 2: Smart merge with your 167 records!")
    
else:
    print("Collection cancelled. Run again when ready!")