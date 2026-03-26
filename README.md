# OSINT Data Platform

Comprehensive Open Source Intelligence (OSINT) data aggregation with React dashboard and Snowflake integration.

## Quick Start

```bash
# 1. Fetch all OSINT data
python3 osint_fetcher.py

# 2. Build dashboard
cd dashboard && npm run build

# 3. Serve dashboard (choose one)
# Option A: npm serve
npx serve -s build -l 3001

# Option B: Python http server  
cd build && python3 -m http.server 3001

# Option C: Open directly in browser
open dashboard/build/index.html

# 4. Load to Snowflake
python3 snowflake_loader.py --connection tspann1 --data osint_data.json

# 5. Full pipeline (fetch + load)
./run_pipeline.sh tspann1
```

## Data Sources (41 total, 38+ working)

### Aviation
| Source | Description | Status |
|--------|-------------|--------|
| OpenSky Network | Global flight tracking | ✅ |
| ADSB Military | Military aircraft | ⚠️ |

### Weather & Air Quality
| Source | Description | Status |
|--------|-------------|--------|
| NWS Alerts | US weather alerts | ✅ |
| Open-Meteo | Global weather (6 cities) | ✅ |
| WAQI | Air Quality Index (6 cities) | ✅ |
| OpenAQ v3 | Global air quality sensors | ✅ |

### Seismic & Disasters
| Source | Description | Status |
|--------|-------------|--------|
| USGS Earthquakes | Global seismic (24h) | ✅ |
| USGS Significant | Major quakes (30 days) | ✅ |
| EMSC | European seismic | ✅ |
| GDACS | Global disasters | ✅ |
| NASA FIRMS | Active wildfires | ✅ |

### Space
| Source | Description | Status |
|--------|-------------|--------|
| CelesTrak | Active satellites | ✅ |
| NOAA Kp Index | Geomagnetic activity | ✅ |
| Solar X-Ray Flux | Solar flares | ✅ |
| Aurora Forecast | Northern lights | ✅ |
| NASA NEO | Near-Earth asteroids | ✅ |
| Space Launches | Upcoming launches | ✅ |
| ISS Position | Station location | ⚠️ |

### Cyber Threat Intelligence
| Source | Description | Status |
|--------|-------------|--------|
| IPSUM | Malicious IPs (Level 3+) | ✅ |
| Feodo Tracker | Botnet C2 servers | ✅ |
| SSL Blacklist | SSL certificate abuse | ✅ |
| URLhaus | Malware URLs | ✅ |
| ThreatFox | IOC database | ✅ |
| Emerging Threats | Compromised IPs | ✅ |
| Blocklist.de | Attack IPs | ✅ |
| CI Army | Bad actor IPs | ✅ |
| OpenPhish | Phishing URLs | ✅ |
| Ransomware Watch | Ransomware activity | ✅ |

### Financial Markets
| Source | Description | Status |
|--------|-------------|--------|
| CoinGecko | Crypto prices | ✅ |
| ExchangeRate API | Currency rates | ✅ |
| Fear & Greed Index | Market sentiment | ✅ |

### Geopolitical
| Source | Description | Status |
|--------|-------------|--------|
| GDELT | Conflict events | ✅ |
| Wikidata | World leaders | ✅ |
| REST Countries | Country profiles | ⚠️ |

### Infrastructure
| Source | Description | Status |
|--------|-------------|--------|
| TfL London | Traffic cameras | ✅ |
| Singapore LTA | Traffic images | ✅ |

## Dashboard Features

**8 Tabs:**
- **Overview**: Global map, stats, weather, air quality
- **Flights**: Live aircraft tracking with map
- **Seismic**: Earthquake map and magnitude distribution
- **Weather**: NWS alerts, global conditions, AQI charts
- **Space**: Kp index, solar flares, asteroids, launches, ISS
- **Threats**: IP/URL threats, phishing, ransomware
- **Markets**: Crypto prices, currency rates, fear/greed
- **Intel**: Countries, world leaders, source status

**Features:**
- Auto-refresh toggle (2 min interval)
- Manual refresh button
- Dark theme
- Large interactive maps (600px)
- Real-time data visualization

## Snowflake Schema

14 tables in `OSINT` schema:

| Table | Description |
|-------|-------------|
| FLIGHTS | Aircraft positions |
| EARTHQUAKES | Seismic events |
| WEATHER_ALERTS | NWS alerts |
| AIR_QUALITY | Sensor readings |
| THREAT_IPS | Malicious IPs |
| THREAT_URLS | Malware/phishing URLs |
| THREAT_INTEL | IOC data |
| SATELLITES | Active satellites |
| SPACE_WEATHER | Kp index, solar data |
| CRYPTO_PRICES | Cryptocurrency prices |
| CURRENCY_RATES | FX rates |
| COUNTRIES | Country profiles |
| WORLD_LEADERS | Heads of state |
| RAW_OSINT_DATA | Raw JSON staging |

## Files

| File | Description |
|------|-------------|
| `osint_fetcher.py` | Main fetcher (41 sources) |
| `snowflake_loader.py` | Snowflake batch loader |
| `run_pipeline.sh` | Full pipeline script |
| `dashboard/` | React dashboard app |
| `App.tsx` | Dashboard component |
| `App.css` | Dark theme styles |
| `favicon.svg` | Custom OSINT icon |

## API Keys (Optional)

```bash
export OPENSKY_USER=your_user
export OPENSKY_PASS=your_pass
export WAQI_TOKEN=your_token
export OPENAQ_KEY=your_key
export OTX_KEY=your_key
```

## Requirements

```
requests
snowflake-connector-python
```

Dashboard:
```
react
recharts
leaflet
react-leaflet
```

## Usage Examples

```bash
# Fetch data only
python3 osint_fetcher.py

# Setup Snowflake schema only
python3 snowflake_loader.py --connection tspann1 --setup-only

# Full load
python3 snowflake_loader.py --connection tspann1 --data osint_data.json

# Query data in Snowflake
SELECT * FROM OSINT.EARTHQUAKES WHERE MAGNITUDE > 4.0;
SELECT COUNT(*) FROM OSINT.THREAT_IPS GROUP BY SOURCE;
```
