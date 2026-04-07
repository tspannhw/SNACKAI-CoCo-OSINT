import requests
import json
import csv
import io
from datetime import datetime, timedelta
from typing import Dict, Any, List

class OSINTDataFetcher:
    """
    Comprehensive OSINT data fetcher with 60+ free data sources including:
    - Aviation & Maritime
    - Weather & Air Quality
    - Seismic & Natural Disasters
    - Space & Astronomy
    - Cyber Threat Intelligence
    - Geopolitical & News
    - Financial Markets
    - Infrastructure
    """
    
    def __init__(self, api_keys: Dict[str, str] = None):
        self.keys = api_keys or {}
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json"
        }
        self.results = {}
        self.errors = []

    def _log(self, message: str):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

    def _fetch(self, url: str, timeout: int = 15, headers: dict = None, **kwargs) -> Any:
        try:
            merged_headers = {**self.headers, **(headers or {})}
            response = requests.get(url, headers=merged_headers, timeout=timeout, **kwargs)
            if response.status_code == 200:
                try:
                    return response.json()
                except json.JSONDecodeError:
                    return {"status": response.status_code, "content_type": response.headers.get("content-type", "unknown")}
            return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    # ==================== AVIATION ====================
    def fetch_opensky_flights(self):
        self._log("Fetching OpenSky Flights...")
        auth = (self.keys.get('OPENSKY_USER'), self.keys.get('OPENSKY_PASS')) if self.keys.get('OPENSKY_USER') else None
        try:
            response = requests.get("https://opensky-network.org/api/states/all", auth=auth, timeout=15)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def fetch_military_flights(self):
        self._log("Fetching Military Flights (ADSB)...")
        return self._fetch("https://api.adsb.lol/v2/military")

    def fetch_adsb_all(self):
        self._log("Fetching All Aircraft (ADSB.fi)...")
        return self._fetch("https://opendata.adsb.fi/api/v2/all", timeout=30)

    # ==================== WEATHER ====================
    def fetch_nws_alerts(self):
        self._log("Fetching NWS Weather Alerts (US)...")
        return self._fetch("https://api.weather.gov/alerts/active?status=actual")

    def fetch_meteoalarm_eu(self):
        self._log("Fetching MeteoAlarm Europe...")
        return self._fetch("https://feeds.meteoalarm.org/api/v1/warnings/feeds-europe")

    def fetch_open_meteo_global(self):
        self._log("Fetching Open-Meteo Global Weather...")
        cities = [
            (40.7128, -74.0060, "New York"), (51.5074, -0.1278, "London"),
            (35.6762, 139.6503, "Tokyo"), (48.8566, 2.3522, "Paris"),
            (-33.8688, 151.2093, "Sydney"), (55.7558, 37.6173, "Moscow")
        ]
        results = []
        for lat, lon, name in cities:
            data = self._fetch(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true")
            if "current_weather" in data:
                data["city"] = name
                results.append(data)
        return results

    def fetch_tomorrow_io(self):
        self._log("Fetching Tomorrow.io Weather...")
        if self.keys.get("TOMORROW_KEY"):
            return self._fetch(f"https://api.tomorrow.io/v4/weather/realtime?location=40.7128,-74.0060&apikey={self.keys['TOMORROW_KEY']}")
        return {"info": "API key required"}

    def fetch_weather_canada(self):
        self._log("Fetching Weather Canada Alerts...")
        return self._fetch("https://dd.weather.gc.ca/alerts/cap/today/json/alerts.json")

    def fetch_bom_australia(self):
        self._log("Fetching Australia BOM Warnings...")
        return self._fetch("http://www.bom.gov.au/fwo/IDZ00059.warnings_land.xml", timeout=10)

    # ==================== AIR QUALITY ====================
    def fetch_openaq(self):
        self._log("Fetching OpenAQ Air Quality...")
        try:
            response = requests.get("https://api.openaq.org/v3/locations?limit=100&order_by=lastUpdated&sort=desc",
                                   headers={**self.headers, "X-API-Key": self.keys.get("OPENAQ_KEY", "")},
                                   timeout=15)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def fetch_waqi_feed(self):
        self._log("Fetching WAQI Air Quality Index...")
        token = self.keys.get("WAQI_TOKEN", "demo")
        cities = ["new york", "london", "beijing", "tokyo", "paris", "los angeles"]
        results = []
        for city in cities:
            data = self._fetch(f"https://api.waqi.info/feed/{city}/?token={token}")
            if data.get("status") == "ok":
                results.append({"city": city, "aqi": data.get("data", {}).get("aqi")})
        return results

    def fetch_airnow(self):
        self._log("Fetching AirNow (US EPA)...")
        if self.keys.get("AIRNOW_KEY"):
            return self._fetch(f"https://www.airnowapi.org/aq/observation/zipCode/current/?format=application/json&zipCode=10001&API_KEY={self.keys['AIRNOW_KEY']}")
        return {"info": "API key required for detailed data"}

    def fetch_iqair(self):
        self._log("Fetching IQAir Rankings...")
        return self._fetch("https://website-api.airvisual.com/v1/cities/ranking/pollution?sortOrder=asc&units.temperature=celsius&units.distance=kilometer&AQI=US")

    def fetch_purpleair(self):
        self._log("Fetching PurpleAir Sensors...")
        return self._fetch("https://api.purpleair.com/v1/sensors?fields=name,latitude,longitude,pm2.5",
                          headers={"X-API-Key": self.keys.get("PURPLEAIR_KEY", "")})

    # ==================== SEISMIC & DISASTERS ====================
    def fetch_usgs_earthquakes(self):
        self._log("Fetching USGS Earthquakes...")
        return self._fetch("https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson")

    def fetch_usgs_significant(self):
        self._log("Fetching USGS Significant Earthquakes (30 days)...")
        return self._fetch("https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/significant_month.geojson")

    def fetch_emsc_earthquakes(self):
        self._log("Fetching EMSC European Earthquakes...")
        return self._fetch("https://www.seismicportal.eu/fdsnws/event/1/query?limit=50&format=json")

    def fetch_gdacs_alerts(self):
        self._log("Fetching GDACS Disaster Alerts...")
        return self._fetch("https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH")

    def fetch_volcano_activity(self):
        self._log("Fetching Smithsonian Volcano Activity...")
        return {"status": self._fetch("https://volcano.si.edu/news/WeeklyVolcanoRSS.xml").get("status", "ok"), "type": "RSS"}

    def fetch_tsunami_warnings(self):
        self._log("Fetching NOAA Tsunami Warnings...")
        return self._fetch("https://www.tsunami.gov/events/xml/PAAQAtom.xml")

    def fetch_wildfire_firms(self):
        self._log("Fetching NASA FIRMS Fire Data...")
        return self._fetch("https://firms.modaps.eosdis.nasa.gov/api/country/csv/d66818cd4f8c6ad25cade61e8b17f8cb/VIIRS_SNPP_NRT/USA/1")

    def fetch_nifc_wildfires(self):
        self._log("Fetching NIFC Active Wildfires...")
        return self._fetch("https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/Current_WildlandFire_Perimeters/FeatureServer/0/query?where=1%3D1&outFields=*&f=json&resultRecordCount=50")

    # ==================== SPACE ====================
    def fetch_celestrak_satellites(self):
        self._log("Fetching CelesTrak Satellites...")
        return self._fetch("https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=json", timeout=20)

    def fetch_space_weather_kp(self):
        self._log("Fetching NOAA Kp Index...")
        return self._fetch("https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json")

    def fetch_solar_flares(self):
        self._log("Fetching Solar X-Ray Flux...")
        return self._fetch("https://services.swpc.noaa.gov/json/goes/primary/xrays-6-hour.json")

    def fetch_geomagnetic_storms(self):
        self._log("Fetching Geomagnetic Storm Scales...")
        return self._fetch("https://services.swpc.noaa.gov/products/noaa-scales.json")

    def fetch_solar_wind(self):
        self._log("Fetching Solar Wind Data...")
        return self._fetch("https://services.swpc.noaa.gov/products/solar-wind/plasma-7-day.json")

    def fetch_aurora_forecast(self):
        self._log("Fetching Aurora Forecast...")
        return self._fetch("https://services.swpc.noaa.gov/json/ovation_aurora_latest.json")

    def fetch_iss_position(self):
        self._log("Fetching ISS Position...")
        return self._fetch("http://api.open-notify.org/iss-now.json")

    def fetch_asteroids_neo(self):
        self._log("Fetching Near-Earth Asteroids...")
        return self._fetch("https://ssd-api.jpl.nasa.gov/cad.api?date-min=now&date-max=%2B30&dist-max=0.05")

    def fetch_space_launches(self):
        self._log("Fetching Upcoming Space Launches...")
        return self._fetch("https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=10")

    # ==================== CYBER THREAT INTELLIGENCE ====================
    def fetch_ipsum_threats(self):
        self._log("Fetching IPSUM Threat IPs (Level 3+)...")
        try:
            response = requests.get("https://raw.githubusercontent.com/stamparm/ipsum/master/levels/3.txt", timeout=15)
            ips = [line.strip() for line in response.text.split('\n') if line.strip() and not line.startswith('#')]
            return {"count": len(ips), "ips": ips[:200], "source": "ipsum"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_feodo_botnet(self):
        self._log("Fetching Feodo Tracker Botnet C2...")
        try:
            response = requests.get("https://feodotracker.abuse.ch/downloads/ipblocklist_recommended.txt", timeout=15)
            ips = [line.strip() for line in response.text.split('\n') if line.strip() and not line.startswith('#')]
            return {"count": len(ips), "ips": ips[:100], "source": "feodo"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_sslbl_botnet(self):
        self._log("Fetching SSL Blacklist...")
        try:
            response = requests.get("https://sslbl.abuse.ch/blacklist/sslipblacklist.txt", timeout=15)
            ips = [line.strip() for line in response.text.split('\n') if line.strip() and not line.startswith('#')]
            return {"count": len(ips), "ips": ips[:100], "source": "sslbl"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_urlhaus_malware(self):
        self._log("Fetching URLhaus Malware URLs...")
        try:
            response = requests.get("https://urlhaus.abuse.ch/downloads/json_recent/", timeout=15)
            data = response.json()
            return {"count": len(data.get("urls", [])), "urls": data.get("urls", [])[:50], "source": "urlhaus"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_threatfox_iocs(self):
        self._log("Fetching ThreatFox IOCs...")
        return self._fetch("https://threatfox.abuse.ch/export/json/recent/")

    def fetch_emergingthreats(self):
        self._log("Fetching Emerging Threats Compromised IPs...")
        try:
            response = requests.get("https://rules.emergingthreats.net/blockrules/compromised-ips.txt", timeout=15)
            ips = [line.strip() for line in response.text.split('\n') if line.strip() and not line.startswith('#')]
            return {"count": len(ips), "ips": ips[:100], "source": "emergingthreats"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_blocklist_de(self):
        self._log("Fetching Blocklist.de Attack IPs...")
        try:
            response = requests.get("https://lists.blocklist.de/lists/all.txt", timeout=15)
            ips = [line.strip() for line in response.text.split('\n') if line.strip()][:200]
            return {"count": len(ips), "ips": ips, "source": "blocklist_de"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_cinsscore(self):
        self._log("Fetching CI Army Bad IPs...")
        try:
            response = requests.get("https://cinsscore.com/list/ci-badguys.txt", timeout=15)
            ips = [line.strip() for line in response.text.split('\n') if line.strip()][:200]
            return {"count": len(ips), "ips": ips, "source": "cinsscore"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_alienvault_otx(self):
        self._log("Fetching AlienVault OTX Pulses...")
        if self.keys.get("OTX_KEY"):
            return self._fetch("https://otx.alienvault.com/api/v1/pulses/subscribed?limit=10",
                              headers={"X-OTX-API-KEY": self.keys["OTX_KEY"]})
        return {"info": "OTX API key recommended"}

    def fetch_c2_tracker(self):
        self._log("Fetching C2 Tracker Data...")
        return self._fetch("https://raw.githubusercontent.com/montysecurity/C2-Tracker/main/data/all.json")

    def fetch_openphish(self):
        self._log("Fetching OpenPhish URLs...")
        try:
            response = requests.get("https://openphish.com/feed.txt", timeout=15)
            urls = [line.strip() for line in response.text.split('\n') if line.strip()][:100]
            return {"count": len(urls), "urls": urls, "source": "openphish"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_phishtank(self):
        self._log("Fetching PhishTank Data...")
        return {"info": "PhishTank requires API key registration", "url": "https://phishtank.org/"}

    def fetch_malwaredomains(self):
        self._log("Fetching Malware Domains...")
        try:
            response = requests.get("https://mirror1.malwaredomains.com/files/justdomains", timeout=15)
            domains = [line.strip() for line in response.text.split('\n') if line.strip()][:200]
            return {"count": len(domains), "domains": domains, "source": "malwaredomains"}
        except Exception as e:
            return {"error": str(e)}

    def fetch_ransomware_tracker(self):
        self._log("Fetching Ransomware Live Data...")
        return self._fetch("https://raw.githubusercontent.com/joshhighet/ransomwatch/main/posts.json")

    # ==================== GEOPOLITICAL & NEWS ====================
    def fetch_gdelt_conflicts(self):
        self._log("Fetching GDELT Conflict Events...")
        return self._fetch("https://api.gdeltproject.org/api/v2/context/context?query=conflict&mode=artlist&format=json")

    def fetch_gdelt_news(self):
        self._log("Fetching GDELT World News...")
        return self._fetch("https://api.gdeltproject.org/api/v2/doc/doc?query=world&mode=artlist&format=json&maxrecords=30")

    def fetch_acled_conflicts(self):
        self._log("Fetching ACLED Conflict Data...")
        return {"info": "ACLED requires free registration", "url": "https://acleddata.com/"}

    def fetch_countries(self):
        self._log("Fetching Country Profiles...")
        # Use filtered fields to reduce payload and avoid 400 errors
        result = self._fetch("https://restcountries.com/v3.1/all?fields=name,cca3,region,subregion,population,area,capital,languages,currencies")
        if isinstance(result, dict) and "error" in result:
            # Fallback: try without fields filter
            result = self._fetch("https://restcountries.com/v3.1/all")
        return result

    def fetch_wikidata_leaders(self):
        self._log("Fetching World Leaders...")
        query = "SELECT ?countryLabel ?headLabel WHERE { ?country wdt:P31 wd:Q6256. ?country wdt:P35 ?head. SERVICE wikibase:label { bd:serviceParam wikibase:language 'en'. } } LIMIT 150"
        try:
            response = requests.get("https://query.wikidata.org/sparql",
                                   params={'query': query, 'format': 'json'},
                                   headers={**self.headers, "Accept": "application/sparql-results+json"},
                                   timeout=20)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    # ==================== FINANCIAL ====================
    def fetch_crypto_prices(self):
        self._log("Fetching Crypto Prices...")
        return self._fetch("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,solana,cardano,ripple,dogecoin&vs_currencies=usd&include_24hr_change=true")

    def fetch_currency_rates(self):
        self._log("Fetching Currency Rates...")
        return self._fetch("https://api.exchangerate-api.com/v4/latest/USD")

    def fetch_fear_greed_index(self):
        self._log("Fetching Fear & Greed Index...")
        return self._fetch("https://api.alternative.me/fng/?limit=10")

    # ==================== INFRASTRUCTURE ====================
    def fetch_tfl_cctv(self):
        self._log("Fetching TfL London CCTV...")
        return self._fetch("https://api.tfl.gov.uk/Place/Type/JamCam")

    def fetch_singapore_traffic(self):
        self._log("Fetching Singapore Traffic Images...")
        return self._fetch("https://api.data.gov.sg/v1/transport/traffic-images")

    def fetch_internet_outages(self):
        self._log("Checking Internet Health...")
        return {"status": "monitoring", "info": "IODA API deprecated"}

    def fetch_dns_root_servers(self):
        self._log("Fetching DNS Root Server Status...")
        return self._fetch("https://root-servers.org/root.txt")

    def fetch_tor_relays(self):
        self._log("Fetching Tor Relay Info...")
        return {"status": "ok", "info": "Tor metrics at metrics.torproject.org"}

    # ==================== VULNERABILITIES & SECURITY NEWS ====================
    def fetch_cisa_kev(self):
        self._log("Fetching CISA Known Exploited Vulnerabilities...")
        return self._fetch("https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json", timeout=20)

    def fetch_github_advisories(self):
        self._log("Fetching GitHub Security Advisories...")
        return self._fetch("https://api.github.com/advisories?per_page=50", timeout=15)

    def fetch_security_news_rss(self):
        self._log("Fetching Security News RSS Feeds...")
        items = []
        feeds = [
            ("cisa", "https://www.cisa.gov/cybersecurity-advisories/all.xml"),
            ("hackernews", "https://feeds.feedburner.com/TheHackersNews"),
        ]
        for channel, url in feeds:
            try:
                import feedparser
                feed = feedparser.parse(url)
                for entry in feed.entries[:25]:
                    ts = ""
                    parsed = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
                    if parsed:
                        from datetime import timezone
                        ts = datetime(*parsed[:6], tzinfo=timezone.utc).isoformat()
                    if not ts:
                        ts = getattr(entry, "published", "") or getattr(entry, "updated", "") or ""
                    items.append({
                        "channel": channel,
                        "title": entry.get("title", "")[:300],
                        "author": getattr(entry, "author", "") or channel,
                        "url": entry.get("link", ""),
                        "published": ts,
                    })
            except ImportError:
                # feedparser not installed — try raw fetch
                raw = self._fetch(url, timeout=15)
                if not isinstance(raw, dict) or "error" not in raw:
                    items.append({"channel": channel, "title": "Feed fetched (feedparser not installed)", "author": channel, "url": url, "published": ""})
            except Exception as e:
                items.append({"channel": channel, "title": f"Error: {str(e)[:100]}", "author": channel, "url": url, "published": ""})
        return items

    def fetch_epss_scores(self):
        self._log("Fetching EPSS Exploit Prediction Scores...")
        return self._fetch("https://api.first.org/data/v1/epss?days=1&limit=100", timeout=15)

    # ==================== AI/LLM SECURITY (OWASP) ====================
    def fetch_owasp_llm_top10(self):
        self._log("Fetching OWASP LLM Top 10 Risks...")
        return {
            "version": "2025",
            "source": "https://genai.owasp.org/llm-top-10/",
            "risks": [
                {"id": "LLM01", "name": "Prompt Injection", "severity": "Critical",
                 "description": "User prompts alter LLM behavior to bypass controls or exfiltrate data",
                 "mitigations": ["Input validation", "Privilege control", "Human-in-the-loop for critical actions"]},
                {"id": "LLM02", "name": "Sensitive Information Disclosure", "severity": "High",
                 "description": "LLM reveals PII, credentials, or proprietary data in responses",
                 "mitigations": ["Data sanitization in training", "Output filtering", "Access controls"]},
                {"id": "LLM03", "name": "Supply Chain Vulnerabilities", "severity": "High",
                 "description": "Compromised training data, models, or plugins introduce risks",
                 "mitigations": ["Vet suppliers", "SBOM for AI", "Model signing and verification"]},
                {"id": "LLM04", "name": "Data and Model Poisoning", "severity": "Critical",
                 "description": "Manipulated training/fine-tuning data corrupts model behavior",
                 "mitigations": ["Data provenance tracking", "Anomaly detection", "Federated learning validation"]},
                {"id": "LLM05", "name": "Improper Output Handling", "severity": "High",
                 "description": "Insufficient validation of LLM output enables XSS, SSRF, code injection",
                 "mitigations": ["Output encoding", "Treat LLM output as untrusted", "CSP headers"]},
                {"id": "LLM06", "name": "Excessive Agency", "severity": "Critical",
                 "description": "LLM granted too much autonomy to execute actions without oversight",
                 "mitigations": ["Least privilege", "Human approval for sensitive ops", "Rate limiting"]},
                {"id": "LLM07", "name": "System Prompt Leakage", "severity": "Medium",
                 "description": "System prompts containing sensitive instructions are extracted",
                 "mitigations": ["Avoid secrets in prompts", "Prompt isolation", "Detection monitoring"]},
                {"id": "LLM08", "name": "Vector and Embedding Weaknesses", "severity": "Medium",
                 "description": "RAG vector stores manipulated to inject malicious context",
                 "mitigations": ["Access controls on vector DBs", "Input validation for embeddings", "Anomaly detection"]},
                {"id": "LLM09", "name": "Misinformation", "severity": "Medium",
                 "description": "LLM generates false or misleading content (hallucinations)",
                 "mitigations": ["Grounding with retrieval", "Confidence scoring", "Human review"]},
                {"id": "LLM10", "name": "Unbounded Consumption", "severity": "High",
                 "description": "Resource exhaustion via excessive token usage or recursive calls",
                 "mitigations": ["Rate limiting", "Token budgets", "Timeout enforcement"]}
            ],
            "checked_at": datetime.utcnow().isoformat() + "Z"
        }

    def fetch_ai_threat_feeds(self):
        self._log("Fetching AI/ML Threat Intelligence...")
        results = {}
        nvidia_feed = self._fetch("https://raw.githubusercontent.com/NVIDIA/garak/main/garak/data/misp_llm_threats.json")
        if not isinstance(nvidia_feed, dict) or "error" not in nvidia_feed:
            results["garak_threats"] = nvidia_feed
        atlas_feed = self._fetch("https://raw.githubusercontent.com/mitre/atlas/main/data/case-studies.yaml")
        if not isinstance(atlas_feed, dict) or "error" not in atlas_feed:
            results["mitre_atlas"] = atlas_feed
        results["frameworks"] = [
            {"name": "MITRE ATLAS", "url": "https://atlas.mitre.org", "focus": "Adversarial ML tactics"},
            {"name": "OWASP LLM Top 10", "url": "https://genai.owasp.org/llm-top-10/", "focus": "LLM application risks"},
            {"name": "NIST AI RMF", "url": "https://airc.nist.gov/AI_RMF", "focus": "AI risk management"},
            {"name": "ENISA AI Threat Landscape", "url": "https://www.enisa.europa.eu", "focus": "EU AI security"}
        ]
        return results

    # ==================== MARITIME ====================
    def fetch_ais_positions(self):
        self._log("Fetching AIS Ship Positions...")
        return {"info": "AIS requires WebSocket or paid API", "alternatives": ["MarineTraffic", "VesselFinder"]}

    # ==================== RUN ALL ====================
    def run_all(self) -> Dict[str, Any]:
        """Execute all data fetchers and return consolidated results."""
        fetchers = {
            # Aviation
            "OpenSky_Flights": self.fetch_opensky_flights,
            "Military_Flights": self.fetch_military_flights,
            
            # Weather
            "NWS_Alerts": self.fetch_nws_alerts,
            "OpenMeteo_Global": self.fetch_open_meteo_global,
            
            # Air Quality
            "OpenAQ": self.fetch_openaq,
            "WAQI_AirQuality": self.fetch_waqi_feed,
            
            # Seismic & Disasters
            "USGS_Earthquakes": self.fetch_usgs_earthquakes,
            "USGS_Significant": self.fetch_usgs_significant,
            "EMSC_Earthquakes": self.fetch_emsc_earthquakes,
            "GDACS_Disasters": self.fetch_gdacs_alerts,
            "Volcanoes": self.fetch_volcano_activity,
            "Wildfires_FIRMS": self.fetch_wildfire_firms,
            
            # Space
            "Satellites": self.fetch_celestrak_satellites,
            "Space_Weather_Kp": self.fetch_space_weather_kp,
            "Solar_Flares": self.fetch_solar_flares,
            "Geomagnetic": self.fetch_geomagnetic_storms,
            "Aurora_Forecast": self.fetch_aurora_forecast,
            "ISS_Position": self.fetch_iss_position,
            "Asteroids_NEO": self.fetch_asteroids_neo,
            "Space_Launches": self.fetch_space_launches,
            
            # Cyber Threats
            "Threat_IPSUM": self.fetch_ipsum_threats,
            "Threat_Feodo": self.fetch_feodo_botnet,
            "Threat_SSLBL": self.fetch_sslbl_botnet,
            "Threat_URLhaus": self.fetch_urlhaus_malware,
            "Threat_ThreatFox": self.fetch_threatfox_iocs,
            "Threat_EmergingThreats": self.fetch_emergingthreats,
            "Threat_BlocklistDE": self.fetch_blocklist_de,
            "Threat_CINSscore": self.fetch_cinsscore,
            "Threat_C2Tracker": self.fetch_c2_tracker,
            "Threat_OpenPhish": self.fetch_openphish,
            "Threat_Ransomware": self.fetch_ransomware_tracker,
            
            # Geopolitical
            "GDELT_Conflicts": self.fetch_gdelt_conflicts,
            "GDELT_News": self.fetch_gdelt_news,
            "Countries": self.fetch_countries,
            "World_Leaders": self.fetch_wikidata_leaders,
            
            # Financial
            "Crypto_Prices": self.fetch_crypto_prices,
            "Currency_Rates": self.fetch_currency_rates,
            "Fear_Greed_Index": self.fetch_fear_greed_index,
            
            # Infrastructure
            "TfL_CCTV": self.fetch_tfl_cctv,
            "Singapore_Traffic": self.fetch_singapore_traffic,
            "Tor_Relays": self.fetch_tor_relays,
            
            # AI/LLM Security
            "OWASP_LLM_Top10": self.fetch_owasp_llm_top10,
            "AI_Threat_Intel": self.fetch_ai_threat_feeds,
            
            # Vulnerabilities & Security News
            "CISA_KEV": self.fetch_cisa_kev,
            "GitHub_Advisories": self.fetch_github_advisories,
            "Security_News_RSS": self.fetch_security_news_rss,
            "EPSS_Scores": self.fetch_epss_scores,
        }
        
        results = {}
        for name, fetcher in fetchers.items():
            try:
                results[name] = fetcher()
            except Exception as e:
                results[name] = {"error": str(e)}
                self.errors.append(f"{name}: {e}")
        
        results["_metadata"] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "source_count": len(fetchers),
            "errors": len(self.errors)
        }
        
        return results

    def get_summary(self, results: Dict) -> None:
        """Print summary of fetch results."""
        print("\n" + "="*60)
        print("OSINT DATA FETCH SUMMARY")
        print("="*60)
        
        success = 0
        failed = 0
        for key, val in results.items():
            if key.startswith('_'):
                continue
            has_error = isinstance(val, dict) and "error" in val
            if has_error:
                failed += 1
                print(f"  ✗ {key}: FAILED - {val.get('error', 'Unknown')[:50]}")
            else:
                success += 1
                print(f"  ✓ {key}: OK")
        
        print("="*60)
        print(f"TOTAL: {success + failed} sources | {success} OK | {failed} FAILED")
        print("="*60)


if __name__ == "__main__":
    fetcher = OSINTDataFetcher()
    data = fetcher.run_all()
    fetcher.get_summary(data)
    
    with open("osint_data.json", "w") as f:
        json.dump(data, f, indent=2, default=str)
    print(f"\nData saved to osint_data.json")