# OSINT Data Platform

Comprehensive Open Source Intelligence (OSINT) data aggregation platform with 45+ public API sources, a React dashboard (11 tabs), Snowflake data warehouse (16 tables), Cortex AI analysis, and a management CLI.

## Quick Start

```bash
# 1. Install dependencies
./manage.sh install

# 2. Fetch all OSINT data (45+ sources)
./manage.sh fetch

# 3. Start dashboard
./manage.sh start

# 4. Load to Snowflake
./manage.sh load --connection tspann1

# 5. Full pipeline (fetch + load)
./manage.sh pipeline --connection tspann1
```

## Data Sources (45 total)

### Aviation
| Source | Description | Status |
|--------|-------------|--------|
| OpenSky Network | Global flight tracking | Working |
| ADSB Military | Military aircraft | Intermittent |

### Weather & Air Quality
| Source | Description | Status |
|--------|-------------|--------|
| NWS Alerts | US weather alerts | Working |
| Open-Meteo | Global weather (6 cities) | Working |
| WAQI | Air Quality Index (6 cities) | Working |
| OpenAQ v3 | Global air quality sensors | Working |

### Seismic & Disasters
| Source | Description | Status |
|--------|-------------|--------|
| USGS Earthquakes | Global seismic (24h) | Working |
| USGS Significant | Major quakes (30 days) | Working |
| EMSC | European seismic | Working |
| GDACS | Global disasters | Working |
| NASA FIRMS | Active wildfires | Working |

### Space
| Source | Description | Status |
|--------|-------------|--------|
| CelesTrak | Active satellites | Working |
| NOAA Kp Index | Geomagnetic activity | Working |
| Solar X-Ray Flux | Solar flares | Working |
| Aurora Forecast | Northern lights | Working |
| NASA NEO | Near-Earth asteroids | Working |
| Space Launches | Upcoming launches | Working |
| ISS Position | Station location | Intermittent |

### Cyber Threat Intelligence
| Source | Description | Status |
|--------|-------------|--------|
| IPSUM | Malicious IPs (Level 3+) | Working |
| Feodo Tracker | Botnet C2 servers | Working |
| SSL Blacklist | SSL certificate abuse | Working |
| URLhaus | Malware URLs | Working |
| ThreatFox | IOC database | Working |
| Emerging Threats | Compromised IPs | Working |
| Blocklist.de | Attack IPs | Working |
| CI Army | Bad actor IPs | Working |
| OpenPhish | Phishing URLs | Working |
| Ransomware Watch | Ransomware activity | Working |

### Vulnerabilities & Security News
| Source | Description | Status |
|--------|-------------|--------|
| CISA KEV | Known Exploited Vulnerabilities | Working |
| GitHub Advisories | Security advisories | Working |
| Security News RSS | CISA + HackerNews feeds | Working |
| EPSS Scores | Exploit Prediction Scoring | Working |

### Financial Markets
| Source | Description | Status |
|--------|-------------|--------|
| CoinGecko | Crypto prices | Working |
| ExchangeRate API | Currency rates | Working |
| Fear & Greed Index | Market sentiment | Working |

### Geopolitical
| Source | Description | Status |
|--------|-------------|--------|
| GDELT | Conflict events | Working |
| Wikidata | World leaders | Working |
| REST Countries | Country profiles | Working |

### Infrastructure
| Source | Description | Status |
|--------|-------------|--------|
| TfL London | Traffic cameras | Working |
| Singapore LTA | Traffic images | Working |

### AI/LLM Security
| Source | Description | Status |
|--------|-------------|--------|
| OWASP LLM Top 10 | LLM security risks (2025) | Working |
| AI Threat Intel | AI security frameworks | Working |

## Dashboard (11 Tabs)

| Tab | Description |
|-----|-------------|
| **Overview** | Global map with flights, quakes, ISS; weather; air quality |
| **Flights** | Live aircraft tracking map with flight statistics |
| **Seismic** | Earthquake map, magnitude distribution, GDACS alerts |
| **Weather** | NWS alerts, global conditions, AQI bar charts |
| **Space** | Kp index, solar flares, asteroids, launches, satellites, ISS |
| **Threats** | IP/URL threats, phishing, ransomware, threat distribution |
| **Vulnerabilities** | CISA KEV table, top vendors chart, ransomware-linked CVEs, GitHub advisories |
| **News** | Security news headlines by channel (CISA, HackerNews), EPSS scores |
| **Markets** | Crypto prices, currency rates, fear/greed index |
| **Intel** | Countries by region, world leaders, data source status |
| **AI-Security** | OWASP LLM Top 10, risk severity, AI security frameworks |

Features: auto-refresh (2 min), manual refresh, dark theme, interactive Leaflet maps, Recharts visualizations.

## Snowflake Schema (16 Tables)

All tables in `OSINT_DB.OSINT`:

| Table | Description | Typical Rows |
|-------|-------------|-------------|
| FLIGHTS | Aircraft positions from OpenSky | ~500 |
| EARTHQUAKES | Seismic events from USGS | ~235 |
| WEATHER_ALERTS | NWS severe weather alerts | ~100 |
| AIR_QUALITY | AQI sensor readings | ~6 |
| THREAT_INTEL | IOC data (ThreatFox, Feodo, SSLBL) | ~1750 |
| THREAT_IPS | Malicious IP addresses | ~400 |
| THREAT_URLS | Malware/phishing URLs | ~100 |
| SATELLITES | Active satellite catalog | ~500 |
| SPACE_WEATHER | Kp index and solar data | ~60 |
| CRYPTO_PRICES | Cryptocurrency prices | ~6 |
| CURRENCY_RATES | Foreign exchange rates | ~165 |
| COUNTRIES | Country profiles with JSON languages/currencies | ~250 |
| WORLD_LEADERS | Heads of state from Wikidata | ~150 |
| RAW_OSINT_DATA | Raw JSON staging (VARIANT column) | ~47 |
| VULNERABILITIES | CISA KEV + GitHub advisories | ~1575 |
| NEWS_FEEDS | Security news from RSS feeds | ~50 |

### Semantic View

`OSINT_DB.OSINT.SV_OSINT_INTELLIGENCE` provides a unified analytical layer across 14 tables with:
- 23 facts (numeric measures)
- 45 dimensions (categorical attributes)
- 20 metrics (pre-defined aggregations like total_flights, avg_magnitude, total_threats)

### Cortex Agent

`OSINT_DB.OSINT.OSINT_ANALYST` is a Snowflake Cortex Agent that answers natural language questions about all OSINT data using the semantic view. Example queries:

```
"What are the top 5 countries by flight count?"
"How many CVEs are linked to ransomware?"
"Show threat distribution by source"
"What is the average earthquake magnitude today?"
```

### AI Analysis Notebook

`osint_ai_analysis.ipynb` runs Cortex AI functions against the loaded data:
- `CORTEX.COMPLETE` for threat assessments and intelligence briefings
- `CORTEX.SENTIMENT` for weather alert sentiment analysis
- `CORTEX.SUMMARIZE` for raw data summarization
- Vulnerability intelligence analysis (top vendors, ransomware assessment)
- Security news briefing generation

## Management CLI (manage.sh)

```bash
./manage.sh <command> [options]
```

| Command | Description |
|---------|-------------|
| `install` | Install Python and Node.js dependencies |
| `setup` | Create Snowflake schema and tables |
| `start` | Start the dashboard dev server |
| `stop` | Stop the dashboard dev server |
| `status` | Show project status (processes, data, deps) |
| `fetch` | Fetch fresh OSINT data from all sources |
| `load` | Load data into Snowflake |
| `pipeline` | Full pipeline: fetch + load |
| `validate` | Validate Python, TypeScript, data files, required files |
| `test` | Run dashboard tests + API smoke tests |
| `logs [N]` | Show recent pipeline logs |
| `analyze` | Run AI analysis notebook |
| `backup` | Backup data files with timestamp |
| `help` | Show help message |

Global option: `--connection NAME` or `-c NAME` (default: `tspann1`)

## Files

| File | Description |
|------|-------------|
| `osint_fetcher.py` | Data fetcher (45+ sources) |
| `snowflake_loader.py` | Snowflake batch loader (16 tables) |
| `osint_ai_analysis.ipynb` | Cortex AI analysis notebook |
| `manage.sh` | Management CLI |
| `run_pipeline.sh` | Legacy pipeline script |
| `pipeline.py` | Python pipeline orchestrator |
| `load_to_snowflake.sql` | SQL DDL reference |
| `requirements.txt` | Python dependencies |
| `dashboard/` | React dashboard app |
| `dashboard/src/App.tsx` | Dashboard component (11 tabs) |
| `dashboard/src/App.css` | Dark theme styles |
| `dashboard/public/favicon.svg` | Custom OSINT icon |

## API Keys (Optional)

```bash
export OPENSKY_USER=your_user
export OPENSKY_PASS=your_pass
export WAQI_TOKEN=your_token
export OPENAQ_KEY=your_key
export OTX_KEY=your_key
```

## Requirements

Python:
```
requests>=2.28.0
snowflake-connector-python>=3.0.0
feedparser>=6.0.0
pandas>=1.5.0
```

Dashboard (Node.js):
```
react, recharts, leaflet, react-leaflet
```

## Usage Examples

```bash
# Fetch data only
./manage.sh fetch

# Setup Snowflake schema
./manage.sh setup --connection tspann1

# Full pipeline
./manage.sh pipeline --connection tspann1

# Validate everything
./manage.sh validate

# Run tests
./manage.sh test

# Run AI analysis
./manage.sh analyze

# Check status
./manage.sh status

# Query data in Snowflake
# SELECT * FROM OSINT_DB.OSINT.EARTHQUAKES WHERE MAGNITUDE > 4.0;
# SELECT VENDOR, COUNT(*) FROM OSINT_DB.OSINT.VULNERABILITIES GROUP BY VENDOR ORDER BY 2 DESC;
# SELECT CHANNEL, COUNT(*) FROM OSINT_DB.OSINT.NEWS_FEEDS GROUP BY CHANNEL;
```
