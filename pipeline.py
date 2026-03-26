#!/usr/bin/env python3
"""
OSINT Pipeline - Fetch data and prepare for Snowflake loading.
Network-independent version using cached data when APIs unavailable.
"""
import json
import os
import shutil
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
DATA_FILE = SCRIPT_DIR / "osint_data.json"
BACKUP_FILE = SCRIPT_DIR / "dashboard_data.json"
DASHBOARD_BUILD = SCRIPT_DIR / "dashboard" / "build"
DASHBOARD_PUBLIC = SCRIPT_DIR / "dashboard" / "public"

def run_pipeline():
    print("=" * 60)
    print("OSINT DATA PIPELINE")
    print(f"Started: {datetime.now()}")
    print("=" * 60)
    
    # Step 1: Try to fetch fresh data, fallback to cached
    print("\n[Step 1/4] Checking data sources...")
    try:
        from osint_fetcher import OSINTDataFetcher
        fetcher = OSINTDataFetcher()
        data = fetcher.run_all()
        fetcher.get_summary(data)
        
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2, default=str)
        print(f"  ✓ Fresh data saved ({DATA_FILE.stat().st_size / 1024 / 1024:.1f} MB)")
    except Exception as e:
        print(f"  ⚠ Fetch failed: {e}")
        if BACKUP_FILE.exists():
            shutil.copy(BACKUP_FILE, DATA_FILE)
            print(f"  ✓ Using cached data ({BACKUP_FILE.stat().st_size / 1024 / 1024:.1f} MB)")
        else:
            print("  ✗ No cached data available")
            return False

    # Step 2: Copy to dashboard
    print("\n[Step 2/4] Updating dashboard...")
    for dest in [DASHBOARD_BUILD, DASHBOARD_PUBLIC]:
        if dest.exists():
            shutil.copy(DATA_FILE, dest / "osint_data.json")
            print(f"  ✓ Copied to {dest.name}/")
    
    # Step 3: Generate Snowflake SQL
    print("\n[Step 3/4] Generating Snowflake load SQL...")
    generate_snowflake_sql()
    print("  ✓ SQL scripts ready")
    
    # Step 4: Summary
    print("\n[Step 4/4] Pipeline complete!")
    print("=" * 60)
    print("NEXT STEPS:")
    print(f"  Dashboard: open {DASHBOARD_BUILD / 'index.html'}")
    print(f"  Snowflake: Run SQL via Cortex Code or snowsql")
    print("=" * 60)
    return True

def generate_snowflake_sql():
    """Generate SQL for loading data to Snowflake."""
    if not DATA_FILE.exists():
        return
    
    with open(DATA_FILE) as f:
        data = json.load(f)
    
    sql_parts = [
        "-- OSINT Data Load (Generated)",
        "-- Run each section via snowflake_sql_execute or snowsql",
        "",
        "-- Setup",
        "CREATE DATABASE IF NOT EXISTS OSINT_DB;",
        "CREATE SCHEMA IF NOT EXISTS OSINT_DB.OSINT;",
        "USE SCHEMA OSINT_DB.OSINT;",
        "",
    ]
    
    def _esc(val):
        """Escape single quotes for SQL string literals."""
        if val is None:
            return "NULL"
        return str(val).replace("'", "''")

    def _num(val):
        """Format a numeric value for SQL, returning NULL for None/empty."""
        if val is None or val == '':
            return "NULL"
        return str(val)

    # Generate INSERT statements for key data
    if "OpenSky_Flights" in data and data["OpenSky_Flights"].get("states"):
        sql_parts.append("-- Flights (sample)")
        sql_parts.append("CREATE OR REPLACE TABLE FLIGHTS (ICAO24 VARCHAR, CALLSIGN VARCHAR, COUNTRY VARCHAR, LON FLOAT, LAT FLOAT, ALT FLOAT);")
        states = data["OpenSky_Flights"]["states"][:50]
        for s in states:
            if len(s) >= 8:
                sql_parts.append(f"INSERT INTO FLIGHTS VALUES ('{_esc(s[0])}', '{_esc(str(s[1]).strip())}', '{_esc(s[2])}', {_num(s[5])}, {_num(s[6])}, {_num(s[7])});")
    
    if "USGS_Earthquakes" in data and data["USGS_Earthquakes"].get("features"):
        sql_parts.append("\n-- Earthquakes")
        sql_parts.append("CREATE OR REPLACE TABLE EARTHQUAKES (ID VARCHAR, MAG FLOAT, PLACE VARCHAR, LON FLOAT, LAT FLOAT);")
        for eq in data["USGS_Earthquakes"]["features"][:30]:
            props = eq.get("properties", {})
            coords = eq.get("geometry", {}).get("coordinates", [None, None])
            sql_parts.append(f"INSERT INTO EARTHQUAKES VALUES ('{_esc(eq.get('id'))}', {_num(props.get('mag'))}, '{_esc(props.get('place', ''))}', {_num(coords[0])}, {_num(coords[1])});")
    
    # Threat_IPSUM returns a dict with {"count": ..., "ips": [...]}, not a list
    threat_ipsum = data.get("Threat_IPSUM", {})
    threat_ips = threat_ipsum.get("ips", []) if isinstance(threat_ipsum, dict) else []
    if threat_ips:
        sql_parts.append("\n-- Threat IPs")
        sql_parts.append("CREATE OR REPLACE TABLE THREAT_IPS (IP VARCHAR, SOURCE VARCHAR);")
        for ip in threat_ips[:100]:
            sql_parts.append(f"INSERT INTO THREAT_IPS VALUES ('{_esc(ip)}', 'IPSUM');")
    
    sql_file = SCRIPT_DIR / "load_data.sql"
    with open(sql_file, "w") as f:
        f.write("\n".join(sql_parts))

if __name__ == "__main__":
    run_pipeline()
