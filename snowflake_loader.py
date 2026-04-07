#!/usr/bin/env python3
"""
Snowflake Batch Loader for OSINT Data
Loads all OSINT data sources into Snowflake tables for analysis.
"""
import os
import json
import snowflake.connector
from datetime import datetime
from typing import Dict, Any, List

class SnowflakeOSINTLoader:
    def __init__(self, connection_name: str = None):
        self.connection_name = connection_name or os.getenv("SNOWFLAKE_CONNECTION_NAME", "tspann1")
        self.conn = None
        self.schema = "OSINT"
        self.database = "OSINT_DB"
        
    def connect(self):
        """Connect to Snowflake using named connection."""
        print(f"Connecting to Snowflake via connection: {self.connection_name}")
        self.conn = snowflake.connector.connect(connection_name=self.connection_name)
        cursor = self.conn.cursor()
        # Ensure database exists and is selected
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
        cursor.execute(f"USE DATABASE {self.database}")
        print(f"Connected to database: {self.database}")
        return self
    
    def setup_schema(self):
        """Create OSINT schema and tables."""
        cursor = self.conn.cursor()
        
        fq_schema = f"{self.database}.{self.schema}"
        
        ddl_statements = [
            f"CREATE SCHEMA IF NOT EXISTS {fq_schema}",
            f"USE SCHEMA {fq_schema}",
            
            # Flights table
            """
            CREATE OR REPLACE TABLE FLIGHTS (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                ICAO24 VARCHAR(10),
                CALLSIGN VARCHAR(20),
                ORIGIN_COUNTRY VARCHAR(100),
                LONGITUDE FLOAT,
                LATITUDE FLOAT,
                ALTITUDE FLOAT,
                VELOCITY FLOAT,
                HEADING FLOAT,
                ON_GROUND BOOLEAN,
                SOURCE VARCHAR(50)
            )
            """,
            
            # Earthquakes table
            """
            CREATE OR REPLACE TABLE EARTHQUAKES (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                EVENT_ID VARCHAR(50),
                MAGNITUDE FLOAT,
                PLACE VARCHAR(500),
                EVENT_TIME TIMESTAMP_NTZ,
                LONGITUDE FLOAT,
                LATITUDE FLOAT,
                DEPTH FLOAT,
                SOURCE VARCHAR(50)
            )
            """,
            
            # Weather Alerts table
            """
            CREATE OR REPLACE TABLE WEATHER_ALERTS (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                ALERT_ID VARCHAR(100),
                EVENT_TYPE VARCHAR(100),
                SEVERITY VARCHAR(50),
                HEADLINE VARCHAR(1000),
                DESCRIPTION TEXT,
                EFFECTIVE TIMESTAMP_NTZ,
                EXPIRES TIMESTAMP_NTZ,
                AREA_DESC VARCHAR(1000),
                SOURCE VARCHAR(50)
            )
            """,
            
            # Air Quality table
            """
            CREATE OR REPLACE TABLE AIR_QUALITY (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                LOCATION_ID VARCHAR(100),
                LOCATION_NAME VARCHAR(200),
                CITY VARCHAR(100),
                COUNTRY VARCHAR(100),
                LATITUDE FLOAT,
                LONGITUDE FLOAT,
                PARAMETER VARCHAR(50),
                VALUE FLOAT,
                UNIT VARCHAR(20),
                LAST_UPDATED TIMESTAMP_NTZ,
                SOURCE VARCHAR(50)
            )
            """,
            
            # Threat Intelligence table
            """
            CREATE OR REPLACE TABLE THREAT_INTEL (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                INDICATOR VARCHAR(500),
                INDICATOR_TYPE VARCHAR(50),
                THREAT_TYPE VARCHAR(100),
                CONFIDENCE VARCHAR(20),
                SOURCE VARCHAR(100),
                FIRST_SEEN TIMESTAMP_NTZ,
                LAST_SEEN TIMESTAMP_NTZ,
                TAGS VARIANT
            )
            """,
            
            # Cyber Threats IPs table
            """
            CREATE OR REPLACE TABLE THREAT_IPS (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                IP_ADDRESS VARCHAR(50),
                SOURCE VARCHAR(100),
                THREAT_LEVEL VARCHAR(20)
            )
            """,
            
            # Malware URLs table
            """
            CREATE OR REPLACE TABLE THREAT_URLS (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                URL VARCHAR(2000),
                THREAT_TYPE VARCHAR(100),
                SOURCE VARCHAR(100),
                STATUS VARCHAR(50)
            )
            """,
            
            # Satellites table
            """
            CREATE OR REPLACE TABLE SATELLITES (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                NORAD_ID INTEGER,
                OBJECT_NAME VARCHAR(100),
                OBJECT_TYPE VARCHAR(50),
                LAUNCH_DATE DATE,
                DECAY_DATE DATE,
                COUNTRY_CODE VARCHAR(10),
                PERIOD FLOAT,
                INCLINATION FLOAT,
                APOGEE FLOAT,
                PERIGEE FLOAT
            )
            """,
            
            # Space Weather table
            """
            CREATE OR REPLACE TABLE SPACE_WEATHER (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                OBSERVATION_TIME TIMESTAMP_NTZ,
                KP_INDEX FLOAT,
                SOLAR_WIND_SPEED FLOAT,
                SOLAR_WIND_DENSITY FLOAT,
                BZ_GSM FLOAT,
                SOURCE VARCHAR(50)
            )
            """,
            
            # Crypto Prices table
            """
            CREATE OR REPLACE TABLE CRYPTO_PRICES (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                SYMBOL VARCHAR(20),
                PRICE_USD FLOAT,
                CHANGE_24H FLOAT,
                SOURCE VARCHAR(50)
            )
            """,
            
            # Currency Rates table
            """
            CREATE OR REPLACE TABLE CURRENCY_RATES (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                BASE_CURRENCY VARCHAR(10),
                TARGET_CURRENCY VARCHAR(10),
                RATE FLOAT,
                SOURCE VARCHAR(50)
            )
            """,
            
            # Countries table
            """
            CREATE OR REPLACE TABLE COUNTRIES (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                COUNTRY_NAME VARCHAR(200),
                OFFICIAL_NAME VARCHAR(500),
                ISO_CODE VARCHAR(10),
                REGION VARCHAR(100),
                SUBREGION VARCHAR(100),
                POPULATION BIGINT,
                AREA FLOAT,
                CAPITAL VARCHAR(200),
                LANGUAGES VARIANT,
                CURRENCIES VARIANT
            )
            """,
            
            # World Leaders table
            """
            CREATE OR REPLACE TABLE WORLD_LEADERS (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                COUNTRY VARCHAR(200),
                LEADER_NAME VARCHAR(200),
                SOURCE VARCHAR(50)
            )
            """,
            
            # Raw JSON staging table
            """
            CREATE OR REPLACE TABLE RAW_OSINT_DATA (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                SOURCE_NAME VARCHAR(100),
                RAW_DATA VARIANT
            )
            """,
            
            # Vulnerabilities table (CISA KEV + GitHub Advisories)
            """
            CREATE OR REPLACE TABLE VULNERABILITIES (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                CVE_ID VARCHAR(30),
                VENDOR VARCHAR(200),
                PRODUCT VARCHAR(300),
                VULNERABILITY_NAME VARCHAR(500),
                DATE_ADDED DATE,
                DUE_DATE DATE,
                KNOWN_RANSOMWARE BOOLEAN,
                SEVERITY VARCHAR(20),
                SOURCE VARCHAR(50)
            )
            """,
            
            # News Feeds table (RSS security news)
            """
            CREATE OR REPLACE TABLE NEWS_FEEDS (
                LOAD_TS TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
                FEED_ID VARCHAR(500),
                CHANNEL VARCHAR(50),
                TITLE VARCHAR(500),
                AUTHOR VARCHAR(200),
                URL VARCHAR(2000),
                PUBLISHED TIMESTAMP_NTZ,
                SOURCE VARCHAR(50)
            )
            """
        ]
        
        for ddl in ddl_statements:
            try:
                cursor.execute(ddl)
                print(f"  ✓ Executed: {ddl[:60]}...")
            except Exception as e:
                print(f"  ✗ Failed: {str(e)[:60]}")
        
        cursor.close()
        print(f"\nSchema {self.schema} setup complete.")
        
    def _use_schema(self, cursor):
        """Set the session to use the target database and schema."""
        cursor.execute(f"USE SCHEMA {self.database}.{self.schema}")

    def load_raw_data(self, data: Dict[str, Any]):
        """Load raw JSON data into staging table."""
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        for source_name, source_data in data.items():
            if source_name.startswith('_'):
                continue
            try:
                cursor.execute(
                    "INSERT INTO RAW_OSINT_DATA (SOURCE_NAME, RAW_DATA) SELECT %s, PARSE_JSON(%s)",
                    (source_name, json.dumps(source_data, default=str))
                )
                print(f"  ✓ Loaded raw: {source_name}")
            except Exception as e:
                print(f"  ✗ Failed raw {source_name}: {str(e)[:50]}")
        
        cursor.close()
    
    def load_flights(self, data: Dict):
        """Load flight data into FLIGHTS table."""
        flights = data.get("OpenSky_Flights", {})
        states = flights.get("states", [])
        if not states:
            print("  - No flight data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for s in states[:500]:  # Limit to 500 flights
            if len(s) >= 12:
                rows.append((
                    s[0], s[1], s[2], s[5], s[6], s[7], s[9], s[10], s[8], "opensky"
                ))
        
        if rows:
            cursor.executemany(
                """INSERT INTO FLIGHTS (ICAO24, CALLSIGN, ORIGIN_COUNTRY, LONGITUDE, LATITUDE, 
                   ALTITUDE, VELOCITY, HEADING, ON_GROUND, SOURCE) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} flights")
        cursor.close()
    
    def load_earthquakes(self, data: Dict):
        """Load earthquake data into EARTHQUAKES table."""
        quakes = data.get("USGS_Earthquakes", {})
        features = quakes.get("features", [])
        if not features:
            print("  - No earthquake data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for f in features:
            props = f.get("properties", {})
            coords = f.get("geometry", {}).get("coordinates", [None, None, None])
            rows.append((
                f.get("id"),
                props.get("mag"),
                props.get("place"),
                datetime.fromtimestamp(props.get("time", 0)/1000) if props.get("time") else None,
                coords[0], coords[1], coords[2],
                "usgs"
            ))
        
        if rows:
            cursor.executemany(
                """INSERT INTO EARTHQUAKES (EVENT_ID, MAGNITUDE, PLACE, EVENT_TIME, 
                   LONGITUDE, LATITUDE, DEPTH, SOURCE) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} earthquakes")
        cursor.close()
    
    def load_weather_alerts(self, data: Dict):
        """Load weather alerts into WEATHER_ALERTS table."""
        alerts = data.get("NWS_Alerts", {})
        features = alerts.get("features", [])
        if not features:
            print("  - No weather alerts to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for f in features[:100]:
            props = f.get("properties", {})
            rows.append((
                props.get("id"),
                props.get("event"),
                props.get("severity"),
                props.get("headline", "")[:1000],
                props.get("description", "")[:5000],
                props.get("effective"),
                props.get("expires"),
                props.get("areaDesc", "")[:1000],
                "nws"
            ))
        
        if rows:
            cursor.executemany(
                """INSERT INTO WEATHER_ALERTS (ALERT_ID, EVENT_TYPE, SEVERITY, HEADLINE, 
                   DESCRIPTION, EFFECTIVE, EXPIRES, AREA_DESC, SOURCE) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} weather alerts")
        cursor.close()
    
    def load_air_quality(self, data: Dict):
        """Load air quality data into AIR_QUALITY table."""
        aq = data.get("OpenAQ", {})
        results = aq.get("results", [])
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        
        # Primary source: OpenAQ
        if results:
            for r in results[:200]:
                coords = r.get("coordinates", {})
                for m in r.get("measurements", []):
                    rows.append((
                        str(r.get("location")),
                        r.get("location"),
                        r.get("city"),
                        r.get("country"),
                        coords.get("latitude"),
                        coords.get("longitude"),
                        m.get("parameter"),
                        m.get("value"),
                        m.get("unit"),
                        m.get("lastUpdated"),
                        "openaq"
                    ))
        
        # Fallback: WAQI Air Quality data
        if not rows:
            waqi = data.get("WAQI_AirQuality", [])
            if isinstance(waqi, list):
                for entry in waqi:
                    if isinstance(entry, dict) and entry.get("aqi") is not None:
                        rows.append((
                            entry.get("city", "unknown"),
                            entry.get("city"),
                            entry.get("city"),
                            None,
                            None,
                            None,
                            "aqi",
                            entry.get("aqi"),
                            "AQI",
                            None,
                            "waqi"
                        ))
        
        if not rows:
            print("  - No air quality data to load")
            cursor.close()
            return
        
        if rows:
            cursor.executemany(
                """INSERT INTO AIR_QUALITY (LOCATION_ID, LOCATION_NAME, CITY, COUNTRY, 
                   LATITUDE, LONGITUDE, PARAMETER, VALUE, UNIT, LAST_UPDATED, SOURCE) 
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} air quality measurements")
        cursor.close()
    
    def load_threat_ips(self, data: Dict):
        """Load threat intelligence IPs into THREAT_IPS table."""
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        sources = [
            ("Threat_IPSUM", "ipsum", "high"),
            ("Threat_Feodo", "feodo", "critical"),
            ("Threat_SSLBL", "sslbl", "high"),
            ("Threat_EmergingThreats", "emergingthreats", "medium"),
            ("Threat_BlocklistDE", "blocklist_de", "medium"),
            ("Threat_CINSscore", "cinsscore", "medium"),
        ]
        
        total = 0
        for source_key, source_name, threat_level in sources:
            source_data = data.get(source_key, {})
            ips = source_data.get("ips", [])
            if ips:
                rows = [(ip, source_name, threat_level) for ip in ips[:100]]
                cursor.executemany(
                    "INSERT INTO THREAT_IPS (IP_ADDRESS, SOURCE, THREAT_LEVEL) VALUES (%s,%s,%s)",
                    rows
                )
                total += len(rows)
        
        print(f"  ✓ Loaded {total} threat IPs")
        cursor.close()
    
    def load_threat_urls(self, data: Dict):
        """Load malware/phishing URLs into THREAT_URLS table."""
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        # URLhaus
        urlhaus = data.get("Threat_URLhaus", {})
        urls = urlhaus.get("urls", [])
        rows = []
        for u in urls[:100]:
            rows.append((
                u.get("url", "")[:2000],
                u.get("threat", "malware"),
                "urlhaus",
                u.get("url_status", "unknown")
            ))
        
        # OpenPhish
        openphish = data.get("Threat_OpenPhish", {})
        phish_urls = openphish.get("urls", [])
        for u in phish_urls[:100]:
            rows.append((u[:2000], "phishing", "openphish", "active"))
        
        if rows:
            cursor.executemany(
                "INSERT INTO THREAT_URLS (URL, THREAT_TYPE, SOURCE, STATUS) VALUES (%s,%s,%s,%s)",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} threat URLs")
        cursor.close()
    
    def load_satellites(self, data: Dict):
        """Load satellite data into SATELLITES table."""
        sats = data.get("Satellites", [])
        if not isinstance(sats, list) or not sats:
            print("  - No satellite data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for s in sats[:500]:
            rows.append((
                s.get("NORAD_CAT_ID"),
                s.get("OBJECT_NAME"),
                s.get("OBJECT_TYPE"),
                s.get("LAUNCH_DATE"),
                s.get("DECAY_DATE"),
                s.get("COUNTRY_CODE"),
                s.get("PERIOD"),
                s.get("INCLINATION"),
                s.get("APOGEE"),
                s.get("PERIGEE")
            ))
        
        if rows:
            cursor.executemany(
                """INSERT INTO SATELLITES (NORAD_ID, OBJECT_NAME, OBJECT_TYPE, LAUNCH_DATE,
                   DECAY_DATE, COUNTRY_CODE, PERIOD, INCLINATION, APOGEE, PERIGEE)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} satellites")
        cursor.close()
    
    def load_space_weather(self, data: Dict):
        """Load space weather data into SPACE_WEATHER table."""
        kp_data = data.get("Space_Weather_Kp", [])
        if not isinstance(kp_data, list) or len(kp_data) < 2:
            print("  - No space weather data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        # Row 0 is header: [time_tag, Kp, a_running, station_count]
        # Rows 1+ are data
        rows = []
        for row in kp_data[1:]:
            if not isinstance(row, list) or len(row) < 2:
                continue
            rows.append((
                row[0],       # OBSERVATION_TIME = time_tag
                float(row[1]) if row[1] else None,  # KP_INDEX
                None,         # SOLAR_WIND_SPEED (not in Kp data)
                None,         # SOLAR_WIND_DENSITY
                None,         # BZ_GSM
                "noaa_swpc"   # SOURCE
            ))
        
        if rows:
            cursor.executemany(
                """INSERT INTO SPACE_WEATHER (OBSERVATION_TIME, KP_INDEX, 
                   SOLAR_WIND_SPEED, SOLAR_WIND_DENSITY, BZ_GSM, SOURCE)
                   VALUES (%s,%s,%s,%s,%s,%s)""",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} space weather observations")
        cursor.close()
    
    def load_threat_intel(self, data: Dict):
        """Load threat intelligence IOCs into THREAT_INTEL table."""
        threatfox = data.get("Threat_ThreatFox", {})
        if not isinstance(threatfox, dict) or not threatfox:
            print("  - No threat intel data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for key, entries in threatfox.items():
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                tags = entry.get("tags", "")
                tags_list = tags.split(",") if isinstance(tags, str) and tags else []
                rows.append((
                    entry.get("ioc_value"),
                    entry.get("ioc_type"),
                    entry.get("threat_type"),
                    str(entry.get("confidence_level", "")),
                    "threatfox",
                    entry.get("first_seen_utc"),
                    entry.get("last_seen_utc"),
                    json.dumps(tags_list)
                ))
        
        if rows:
            # Use staging table to handle VARIANT column efficiently
            cursor.execute("""CREATE OR REPLACE TEMPORARY TABLE THREAT_INTEL_STG (
                INDICATOR VARCHAR(500), INDICATOR_TYPE VARCHAR(50), THREAT_TYPE VARCHAR(100),
                CONFIDENCE VARCHAR(20), SOURCE VARCHAR(100), FIRST_SEEN VARCHAR(50),
                LAST_SEEN VARCHAR(50), TAGS_JSON VARCHAR(2000))""")
            cursor.executemany(
                """INSERT INTO THREAT_INTEL_STG VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            cursor.execute("""INSERT INTO THREAT_INTEL 
                (INDICATOR, INDICATOR_TYPE, THREAT_TYPE, CONFIDENCE, SOURCE, FIRST_SEEN, LAST_SEEN, TAGS)
                SELECT INDICATOR, INDICATOR_TYPE, THREAT_TYPE, CONFIDENCE, SOURCE,
                       TRY_TO_TIMESTAMP_NTZ(FIRST_SEEN), TRY_TO_TIMESTAMP_NTZ(LAST_SEEN),
                       TRY_PARSE_JSON(TAGS_JSON)
                FROM THREAT_INTEL_STG""")
            cursor.execute("DROP TABLE IF EXISTS THREAT_INTEL_STG")
            print(f"  ✓ Loaded {len(rows)} threat intel IOCs")
        cursor.close()
    
    def load_crypto_prices(self, data: Dict):
        """Load crypto prices into CRYPTO_PRICES table."""
        crypto = data.get("Crypto_Prices", {})
        if not crypto or "error" in crypto:
            print("  - No crypto data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for symbol, info in crypto.items():
            if isinstance(info, dict):
                rows.append((
                    symbol.upper(),
                    info.get("usd"),
                    info.get("usd_24h_change"),
                    "coingecko"
                ))
        
        if rows:
            cursor.executemany(
                "INSERT INTO CRYPTO_PRICES (SYMBOL, PRICE_USD, CHANGE_24H, SOURCE) VALUES (%s,%s,%s,%s)",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} crypto prices")
        cursor.close()
    
    def load_currency_rates(self, data: Dict):
        """Load currency rates into CURRENCY_RATES table."""
        fx = data.get("Currency_Rates", {})
        rates = fx.get("rates", {})
        base = fx.get("base", "USD")
        if not rates:
            print("  - No currency data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = [(base, currency, rate, "exchangerate-api") for currency, rate in rates.items()]
        
        if rows:
            cursor.executemany(
                "INSERT INTO CURRENCY_RATES (BASE_CURRENCY, TARGET_CURRENCY, RATE, SOURCE) VALUES (%s,%s,%s,%s)",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} currency rates")
        cursor.close()
    
    def load_countries(self, data: Dict):
        """Load country profiles into COUNTRIES table."""
        countries = data.get("Countries", [])
        if not isinstance(countries, list) or not countries:
            print("  - No country data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for c in countries:
            name = c.get("name", {})
            rows.append((
                name.get("common"),
                name.get("official"),
                c.get("cca3"),
                c.get("region"),
                c.get("subregion"),
                c.get("population"),
                c.get("area"),
                c.get("capital", [None])[0] if c.get("capital") else None,
                json.dumps(c.get("languages", {})),
                json.dumps(c.get("currencies", {}))
            ))
        
        if rows:
            cursor.execute("""CREATE OR REPLACE TEMPORARY TABLE COUNTRIES_STG (
                COUNTRY_NAME VARCHAR(200), OFFICIAL_NAME VARCHAR(300), ISO_CODE VARCHAR(10),
                REGION VARCHAR(100), SUBREGION VARCHAR(100), POPULATION NUMBER,
                AREA FLOAT, CAPITAL VARCHAR(200), LANGUAGES_JSON VARCHAR(4000),
                CURRENCIES_JSON VARCHAR(4000))""")
            cursor.executemany(
                """INSERT INTO COUNTRIES_STG VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            cursor.execute("""INSERT INTO COUNTRIES 
                (COUNTRY_NAME, OFFICIAL_NAME, ISO_CODE, REGION, SUBREGION, 
                 POPULATION, AREA, CAPITAL, LANGUAGES, CURRENCIES)
                SELECT COUNTRY_NAME, OFFICIAL_NAME, ISO_CODE, REGION, SUBREGION,
                       POPULATION, AREA, CAPITAL,
                       TRY_PARSE_JSON(LANGUAGES_JSON),
                       TRY_PARSE_JSON(CURRENCIES_JSON)
                FROM COUNTRIES_STG""")
            cursor.execute("DROP TABLE IF EXISTS COUNTRIES_STG")
            print(f"  ✓ Loaded {len(rows)} countries")
        cursor.close()
    
    def load_world_leaders(self, data: Dict):
        """Load world leaders into WORLD_LEADERS table."""
        leaders = data.get("World_Leaders", {})
        bindings = leaders.get("results", {}).get("bindings", [])
        if not bindings:
            print("  - No world leaders data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for b in bindings:
            rows.append((
                b.get("countryLabel", {}).get("value"),
                b.get("headLabel", {}).get("value"),
                "wikidata"
            ))
        
        if rows:
            cursor.executemany(
                "INSERT INTO WORLD_LEADERS (COUNTRY, LEADER_NAME, SOURCE) VALUES (%s,%s,%s)",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} world leaders")
        cursor.close()
    
    def load_vulnerabilities(self, data: Dict):
        """Load vulnerability data from CISA KEV and GitHub Advisories."""
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        rows = []
        
        # CISA Known Exploited Vulnerabilities
        kev = data.get("CISA_KEV", {})
        vulns = kev.get("vulnerabilities", [])
        for v in vulns:
            rows.append((
                v.get("cveID"),
                v.get("vendorProject"),
                v.get("product"),
                v.get("vulnerabilityName", "")[:500],
                v.get("dateAdded"),
                v.get("dueDate"),
                v.get("knownRansomwareCampaignUse", "Unknown") == "Known",
                None,  # CISA KEV doesn't include CVSS severity
                "cisa_kev"
            ))
        
        # GitHub Security Advisories
        advisories = data.get("GitHub_Advisories", [])
        if isinstance(advisories, list):
            for a in advisories[:100]:
                if not isinstance(a, dict):
                    continue
                cve_id = a.get("cve_id")
                if not cve_id:
                    continue
                severity = a.get("severity", "")
                rows.append((
                    cve_id,
                    (a.get("identifiers", [{}])[0].get("value", "") if a.get("identifiers") else ""),
                    a.get("summary", "")[:300],
                    a.get("summary", "")[:500],
                    a.get("published_at", "")[:10] if a.get("published_at") else None,
                    None,  # No due date from GitHub
                    False,
                    severity.upper() if severity else None,
                    "github_advisory"
                ))
        
        if not rows:
            print("  - No vulnerability data to load")
            cursor.close()
            return
        
        if rows:
            cursor.executemany(
                """INSERT INTO VULNERABILITIES (CVE_ID, VENDOR, PRODUCT, VULNERABILITY_NAME,
                   DATE_ADDED, DUE_DATE, KNOWN_RANSOMWARE, SEVERITY, SOURCE)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} vulnerabilities")
        cursor.close()
    
    def load_news_feeds(self, data: Dict):
        """Load security news RSS feed items into NEWS_FEEDS table."""
        items = data.get("Security_News_RSS", [])
        if not isinstance(items, list) or not items:
            print("  - No news feed data to load")
            return
        
        cursor = self.conn.cursor()
        self._use_schema(cursor)
        
        rows = []
        for item in items:
            if not isinstance(item, dict):
                continue
            url = item.get("url", "")
            feed_id = url[-200:] if url else item.get("title", "")[:200]
            rows.append((
                feed_id,
                item.get("channel", "unknown"),
                item.get("title", "")[:500],
                item.get("author", "")[:200],
                url[:2000],
                item.get("published") or None,
                "rss"
            ))
        
        if rows:
            cursor.executemany(
                """INSERT INTO NEWS_FEEDS (FEED_ID, CHANNEL, TITLE, AUTHOR, URL, PUBLISHED, SOURCE)
                   VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                rows
            )
            print(f"  ✓ Loaded {len(rows)} news feed items")
        cursor.close()
    
    def load_all(self, data: Dict):
        """Load all OSINT data into Snowflake tables."""
        print("\n" + "="*60)
        print("LOADING OSINT DATA TO SNOWFLAKE")
        print("="*60)
        
        print("\n[1/16] Loading raw JSON data...")
        self.load_raw_data(data)
        
        print("\n[2/16] Loading flights...")
        self.load_flights(data)
        
        print("\n[3/16] Loading earthquakes...")
        self.load_earthquakes(data)
        
        print("\n[4/16] Loading weather alerts...")
        self.load_weather_alerts(data)
        
        print("\n[5/16] Loading air quality...")
        self.load_air_quality(data)
        
        print("\n[6/16] Loading threat IPs...")
        self.load_threat_ips(data)
        
        print("\n[7/16] Loading threat URLs...")
        self.load_threat_urls(data)
        
        print("\n[8/16] Loading satellites...")
        self.load_satellites(data)
        
        print("\n[9/16] Loading space weather...")
        self.load_space_weather(data)
        
        print("\n[10/16] Loading threat intel IOCs...")
        self.load_threat_intel(data)
        
        print("\n[11/16] Loading crypto prices...")
        self.load_crypto_prices(data)
        
        print("\n[12/16] Loading currency rates...")
        self.load_currency_rates(data)
        
        print("\n[13/16] Loading countries...")
        self.load_countries(data)
        
        print("\n[14/16] Loading world leaders...")
        self.load_world_leaders(data)
        
        print("\n[15/16] Loading vulnerabilities...")
        self.load_vulnerabilities(data)
        
        print("\n[16/16] Loading news feeds...")
        self.load_news_feeds(data)
        
        self.conn.commit()
        print("\n" + "="*60)
        print("LOAD COMPLETE")
        print("="*60)
    
    def close(self):
        if self.conn:
            self.conn.close()
            print("Connection closed.")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Load OSINT data into Snowflake")
    parser.add_argument("--connection", "-c", default="tspann1", help="Snowflake connection name")
    parser.add_argument("--data", "-d", default="osint_data.json", help="JSON data file to load")
    parser.add_argument("--setup-only", action="store_true", help="Only create schema/tables")
    args = parser.parse_args()
    
    loader = SnowflakeOSINTLoader(connection_name=args.connection)
    loader.connect()
    
    print("\nSetting up schema and tables...")
    loader.setup_schema()
    
    if not args.setup_only:
        print(f"\nLoading data from {args.data}...")
        with open(args.data, "r") as f:
            data = json.load(f)
        loader.load_all(data)
    
    loader.close()
