# ✈️ Aviation Safety Analytics Platform

An end-to-end data engineering and analytics project built on **Azure cloud infrastructure**, processing **38,000+ aviation accident records** spanning over 100 years of aviation history.

![Azure](https://img.shields.io/badge/Azure-0078D4?style=flat&logo=microsoftazure&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=flat&logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat&logo=powerbi&logoColor=black)

---

## 📊 Project Overview

This project demonstrates a complete data engineering pipeline that:
- Collects aviation accident data from multiple sources (NTSB, Aviation Safety Network)
- Processes and transforms raw data using Python
- Stores data in Azure cloud infrastructure
- Provides interactive dashboards for safety trend analysis

### Key Metrics
| Metric | Value |
|--------|-------|
| Total Records | 38,712+ |
| Data Sources | 3 (Original, ASN, NTSB) |
| Time Span | 1919 - 2025 |
| Geographic Coverage | Worldwide |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      DATA SOURCES                           │
│  • NTSB Database (29,708 records)                          │
│  • ASN Web Scraping (31,301 records)                       │
│  • Original Dataset (167 records)                          │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              AZURE BLOB STORAGE (Data Lake)                 │
│  • Raw data ingestion                                       │
│  • Partitioned by year/month                               │
│  • Parquet format for efficiency                           │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              AZURE DATA FACTORY (ETL Pipeline)              │
│  • Automated data transformation                            │
│  • Scheduled daily triggers                                 │
│  • Error handling & monitoring                              │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              AZURE SQL DATABASE                             │
│  • Normalized schema (4 tables)                            │
│  • Stored procedures for analytics                         │
│  • Optimized for BI queries                                │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                    POWER BI                                 │
│  • Executive Summary Dashboard                              │
│  • Aircraft & Operator Analysis                             │
│  • Risk & Severity Analysis                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Technologies Used

### Cloud Services
- **Azure Blob Storage** - Data lake for raw and processed data
- **Azure SQL Database** - Relational database for analytics
- **Azure Data Factory** - ETL orchestration and scheduling

### Development
- **Python 3.x** - Data collection, transformation, and loading
- **pandas** - Data manipulation and analysis
- **pyodbc** - SQL database connectivity
- **BeautifulSoup** - Web scraping
- **python-dotenv** - Environment variable management

### Visualization
- **Power BI** - Interactive dashboards
- **Matplotlib/Seaborn** - Python visualizations

---

## 📁 Project Structure

```
aviation_analytics/
│
├── config.py                    # Configuration (reads from .env)
├── env.example.txt              # Environment variables template
│
├── ultimate_aviation_collector.py   # ASN web scraper
├── ntsb_final_fixed.py              # NTSB data extractor & merger
├── Fix_Date_Schemas.py              # Data cleaning & standardization
│
├── load_to_sql.py               # SQL data loader
├── SQLdatabaseupdate.py         # Database update script
├── sql_analysis.py              # Analytics queries & visualizations
├── testsqlconnection.py         # Connection testing utility
│
├── partition_data.py            # Azure blob partitioning
├── azurestoragebasicspy/        # Azure storage utilities
│   └── azure_storage_basics.py
│
├── test_formats.py              # Format comparison (CSV/JSON/Parquet)
└── sampleformatfiles/           # Sample data files
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Azure account with SQL Database and Storage Account
- ODBC Driver 18 for SQL Server

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Sat-ish77/aviation_analytics.git
   cd aviation_analytics
   ```

2. **Install dependencies**
   ```bash
   pip install pandas pyodbc azure-storage-blob python-dotenv beautifulsoup4 requests tqdm matplotlib seaborn pyarrow
   ```

3. **Configure environment variables**
   ```bash
   # Copy the template
   cp env.example.txt .env
   
   # Edit with your Azure credentials
   notepad .env  # Windows
   nano .env     # Linux/Mac
   ```

4. **Test the connection**
   ```bash
   python testsqlconnection.py
   ```

### Environment Variables

Create a `.env` file with your Azure credentials:

```env
# Azure SQL Database
AZURE_SQL_SERVER=your-server.database.windows.net
AZURE_SQL_DATABASE=your-database
AZURE_SQL_USERNAME=your-username
AZURE_SQL_PASSWORD=your-password

# Azure Storage Account
AZURE_STORAGE_ACCOUNT_NAME=your-storage-account
AZURE_STORAGE_ACCOUNT_KEY=your-storage-key
AZURE_STORAGE_CONNECTION_STRING=your-connection-string
```

---

## 📈 Database Schema

```sql
-- Normalized relational schema
aviation.crashes           -- Main accident records (38K+ rows)
aviation.aircraft_types    -- Aircraft make/model lookup
aviation.operators         -- Airline/operator information
aviation.damage_types      -- Damage severity classifications
aviation.crash_statistics  -- Aggregated statistics
```

### Key Calculated Fields
- `severity_score` - Numerical risk score (1-5)
- `risk_level` - Categorical (Low/Medium/High/Critical)
- `has_fatalities` - Boolean flag for quick filtering

---

## 📊 Sample Analytics

```python
# Top operators by crash count
SELECT TOP 10
    o.operator_name,
    COUNT(*) as total_crashes,
    SUM(c.fatalities) as total_fatalities
FROM aviation.crashes c
JOIN aviation.operators o ON c.operator_id = o.operator_id
GROUP BY o.operator_name
ORDER BY total_crashes DESC
```

---

## 🔐 Security

- All credentials stored in environment variables
- `.env` file excluded from version control
- Azure SQL firewall configured for specific IPs
- Connection strings use TLS encryption

---

## 📝 Data Sources

| Source | Records | Coverage | Type |
|--------|---------|----------|------|
| NTSB | 29,708 | USA (1962-2025) | Official Database |
| ASN | 31,301 | Worldwide (1919-2025) | Web Scraping |
| Original | 167 | Curated Sample | Manual Collection |

**After deduplication:** 38,712 unique records

---

## 🎯 Future Enhancements

- [ ] Azure Databricks integration for big data processing
- [ ] Machine learning for accident risk prediction
- [ ] Real-time data ingestion from aviation feeds
- [ ] Natural language chatbot for data queries
- [ ] Public-facing Streamlit dashboard

---

## 👤 Author

**Satish Dipendra**

- GitHub: [@Sat-ish77](https://github.com/Sat-ish77)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙏 Acknowledgments

- [NTSB](https://www.ntsb.gov/) - National Transportation Safety Board for providing open aviation data
- [Aviation Safety Network](https://aviation-safety.net/) - Comprehensive aviation accident database

