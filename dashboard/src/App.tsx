import React, { useState, useEffect, useCallback } from 'react';
import { MapContainer, TileLayer, Popup, CircleMarker } from 'react-leaflet';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line, AreaChart, Area } from 'recharts';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import './App.css';

delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8', '#82ca9d', '#ffc658', '#ff7300'];

function App() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);
  const [activeTab, setActiveTab] = useState('overview');
  const [autoRefresh, setAutoRefresh] = useState(false);

  const loadData = useCallback(async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true);
    try {
      const res = await fetch('/osint_data.json?t=' + Date.now());
      const d = await res.json();
      setData(d);
      setLastUpdate(new Date());
    } catch (e) {
      console.error('Failed to load data:', e);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => { loadData(); }, [loadData]);
  useEffect(() => {
    if (!autoRefresh) return;
    const interval = setInterval(() => loadData(true), 120000);
    return () => clearInterval(interval);
  }, [autoRefresh, loadData]);

  if (loading) return <div className="loading"><div className="spinner"></div>Loading OSINT Data...</div>;
  if (!data) return <div className="error">Failed to load data</div>;

  // Extract data
  const flights = data.OpenSky_Flights?.states?.slice(0, 150) || [];
  const earthquakes = data.USGS_Earthquakes?.features?.slice(0, 100) || [];
  const significantQuakes = data.USGS_Significant?.features || [];
  const satellites = Array.isArray(data.Satellites) ? data.Satellites.slice(0, 200) : [];
  const spaceWeather = Array.isArray(data.Space_Weather_Kp) ? data.Space_Weather_Kp.slice(1) : [];
  const solarFlares = Array.isArray(data.Solar_Flares) ? data.Solar_Flares : [];
  const countries = Array.isArray(data.Countries) ? data.Countries : [];
  const weatherAlerts = data.NWS_Alerts?.features || [];
  const globalWeather = data.OpenMeteo_Global || [];
  const airQuality = data.WAQI_AirQuality || [];
  const asteroids = data.Asteroids_NEO?.data || [];
  const spaceLaunches = data.Space_Launches?.results || [];
  const cryptoPrices = data.Crypto_Prices || {};
  const currencyRates = data.Currency_Rates?.rates || {};
  const fearGreed = data.Fear_Greed_Index?.data || [];
  const issPosition = data.ISS_Position?.iss_position;
  const aurora = data.Aurora_Forecast;
  
  // Threat Intel
  const threatIpsum = data.Threat_IPSUM || {};
  const threatFeodo = data.Threat_Feodo || {};
  const threatSSLBL = data.Threat_SSLBL || {};
  const threatURLhaus = data.Threat_URLhaus || {};
  const threatOpenPhish = data.Threat_OpenPhish || {};
  const threatRansomware = data.Threat_Ransomware || [];
  const gdacsDisasters = data.GDACS_Disasters?.features || [];

  // Vulnerabilities & Security News
  const cisaKev = data.CISA_KEV?.vulnerabilities || [];
  const githubAdvisories = Array.isArray(data.GitHub_Advisories) ? data.GitHub_Advisories : [];
  const securityNews = Array.isArray(data.Security_News_RSS) ? data.Security_News_RSS : [];
  const epssScores = data.EPSS_Scores?.data || [];
  
  // Aggregations
  const flightsByCountry = flights.reduce((acc: Record<string, number>, f: any) => {
    const country = f[2] || 'Unknown';
    acc[country] = (acc[country] || 0) + 1;
    return acc;
  }, {});
  const flightChartData = Object.entries(flightsByCountry).sort((a, b) => (b[1] as number) - (a[1] as number)).slice(0, 10).map(([name, value]) => ({ name, value }));

  const quakeMagnitudes = earthquakes.reduce((acc: Record<string, number>, q: any) => {
    const mag = Math.floor(q.properties?.mag || 0);
    const key = `M${mag}`;
    acc[key] = (acc[key] || 0) + 1;
    return acc;
  }, {});
  const quakeChartData = Object.entries(quakeMagnitudes).sort((a, b) => a[0].localeCompare(b[0])).map(([name, value]) => ({ name, value }));

  const kpData = spaceWeather.slice(-30).map((item: any, i: number) => ({
    time: item[0]?.slice(5, 16) || `${i}`,
    kp: parseFloat(item[1]) || 0,
  }));

  const solarData = solarFlares.slice(-50).map((item: any) => ({
    time: item.time_tag?.slice(11, 16) || '',
    flux: item.flux || 0,
  }));

  const regionData = countries.reduce((acc: Record<string, number>, c: any) => {
    const region = c.region || 'Unknown';
    acc[region] = (acc[region] || 0) + 1;
    return acc;
  }, {});
  const regionChartData = Object.entries(regionData).filter(([n]) => n !== 'Unknown').map(([name, value]) => ({ name, value }));

  const totalThreats = (threatIpsum.count || 0) + (threatFeodo.count || 0) + (threatSSLBL.count || 0) + (threatURLhaus.count || 0) + (threatOpenPhish.count || 0);
  const sourceCount = data._metadata?.source_count || Object.keys(data).filter(k => !k.startsWith('_')).length;

  // Vulnerability aggregations
  const vulnByVendor = cisaKev.reduce((acc: Record<string, number>, v: any) => {
    const vendor = v.vendorProject || 'Unknown';
    acc[vendor] = (acc[vendor] || 0) + 1;
    return acc;
  }, {});
  const vulnVendorChart = Object.entries(vulnByVendor).sort((a, b) => (b[1] as number) - (a[1] as number)).slice(0, 10).map(([name, value]) => ({ name, value }));
  const ransomwareCount = cisaKev.filter((v: any) => v.knownRansomwareCampaignUse === 'Known').length;
  const totalVulns = cisaKev.length + githubAdvisories.length;

  // News by channel
  const newsByChannel = securityNews.reduce((acc: Record<string, any[]>, n: any) => {
    const ch = n.channel || 'other';
    if (!acc[ch]) acc[ch] = [];
    acc[ch].push(n);
    return acc;
  }, {});

  const tabs = ['overview', 'flights', 'seismic', 'weather', 'space', 'threats', 'vulnerabilities', 'news', 'markets', 'intel', 'ai-security'];

  return (
    <div className="dashboard">
      <header className="header">
        <div className="header-left">
          <img src="/favicon.svg" alt="OSINT" className="logo-icon" />
          <h1>OSINT Dashboard</h1>
        </div>
        <div className="header-center">
          <div className="stats">
            <div className="stat"><span className="stat-value">{flights.length}</span><span className="stat-label">Flights</span></div>
            <div className="stat"><span className="stat-value">{earthquakes.length}</span><span className="stat-label">Quakes</span></div>
            <div className="stat"><span className="stat-value">{weatherAlerts.length}</span><span className="stat-label">Alerts</span></div>
            <div className="stat threat"><span className="stat-value">{totalThreats.toLocaleString()}</span><span className="stat-label">Threats</span></div>
            <div className="stat"><span className="stat-value">{totalVulns.toLocaleString()}</span><span className="stat-label">CVEs</span></div>
            <div className="stat"><span className="stat-value">{sourceCount}</span><span className="stat-label">Sources</span></div>
          </div>
        </div>
        <div className="header-right">
          <label className="auto-refresh"><input type="checkbox" checked={autoRefresh} onChange={e => setAutoRefresh(e.target.checked)} /> Auto</label>
          <button className={`refresh-btn ${refreshing ? 'spinning' : ''}`} onClick={() => loadData(true)} disabled={refreshing}>↻</button>
          {lastUpdate && <span className="last-update">{lastUpdate.toLocaleTimeString()}</span>}
        </div>
      </header>

      <nav className="tabs">
        {tabs.map(tab => (
          <button key={tab} className={activeTab === tab ? 'active' : ''} onClick={() => setActiveTab(tab)}>
            {tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </nav>

      <main className="content">
        {activeTab === 'overview' && (
          <div className="grid">
            <div className="card map-card">
              <h3>🌍 Global Activity Map</h3>
              <MapContainer center={[20, 0]} zoom={2} style={{ height: '550px', width: '100%' }}>
                <TileLayer url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png" />
                {flights.slice(0, 50).map((f: any, i: number) => f[5] && f[6] && (
                  <CircleMarker key={`f-${i}`} center={[f[6], f[5]]} radius={3} pathOptions={{ color: '#00ff00', fillOpacity: 0.7 }}>
                    <Popup>{f[1] || 'Aircraft'} - {f[2]}</Popup>
                  </CircleMarker>
                ))}
                {earthquakes.slice(0, 30).map((q: any, i: number) => {
                  const coords = q.geometry?.coordinates;
                  const mag = q.properties?.mag || 1;
                  return coords && (
                    <CircleMarker key={`q-${i}`} center={[coords[1], coords[0]]} radius={Math.max(4, mag * 2.5)}
                      pathOptions={{ color: mag >= 5 ? '#ff0000' : mag >= 3 ? '#ff8800' : '#ffff00', fillOpacity: 0.6 }}>
                      <Popup>M{mag.toFixed(1)} - {q.properties?.place}</Popup>
                    </CircleMarker>
                  );
                })}
                {issPosition && (
                  <CircleMarker center={[parseFloat(issPosition.latitude), parseFloat(issPosition.longitude)]} radius={10}
                    pathOptions={{ color: '#FFD700', fillOpacity: 1 }}>
                    <Popup><strong>🛸 ISS</strong><br/>International Space Station</Popup>
                  </CircleMarker>
                )}
              </MapContainer>
            </div>

            <div className="card">
              <h3>✈️ Flights by Country</h3>
              <ResponsiveContainer width="100%" height={350}>
                <BarChart data={flightChartData} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                  <XAxis type="number" tick={{ fill: '#aaa' }} />
                  <YAxis dataKey="name" type="category" tick={{ fill: '#aaa', fontSize: 11 }} width={100} />
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                  <Bar dataKey="value" fill="#00C49F" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="card">
              <h3>🌡️ Global Weather</h3>
              <div className="weather-grid">
                {globalWeather.map((w: any, i: number) => (
                  <div key={i} className="weather-item">
                    <span className="weather-city">{w.city}</span>
                    <span className="weather-temp">{w.current_weather?.temperature}°C</span>
                    <span className="weather-wind">💨 {w.current_weather?.windspeed} km/h</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <h3>🌬️ Air Quality Index</h3>
              <div className="aqi-grid">
                {airQuality.map((a: any, i: number) => (
                  <div key={i} className={`aqi-item aqi-${a.aqi < 50 ? 'good' : a.aqi < 100 ? 'moderate' : a.aqi < 150 ? 'unhealthy' : 'hazardous'}`}>
                    <span className="aqi-city">{a.city}</span>
                    <span className="aqi-value">{a.aqi}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'flights' && (
          <div className="grid">
            <div className="card wide">
              <h3>✈️ Live Flight Tracker ({flights.length} aircraft)</h3>
              <MapContainer center={[30, -10]} zoom={3} style={{ height: '600px', width: '100%' }}>
                <TileLayer url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png" />
                {flights.map((f: any, i: number) => f[5] && f[6] && (
                  <CircleMarker key={i} center={[f[6], f[5]]} radius={4} pathOptions={{ color: '#00ff00', fillOpacity: 0.7 }}>
                    <Popup>
                      <strong>{f[1]?.trim() || 'N/A'}</strong><br />
                      Country: {f[2]}<br />
                      Altitude: {f[7] ? `${Math.round(f[7])}m` : 'N/A'}<br />
                      Velocity: {f[9] ? `${Math.round(f[9])} m/s` : 'N/A'}
                    </Popup>
                  </CircleMarker>
                ))}
              </MapContainer>
            </div>
            <div className="card">
              <h3>📊 Flight Statistics</h3>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={flightChartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                  <XAxis dataKey="name" tick={{ fill: '#aaa', fontSize: 10 }} angle={-45} textAnchor="end" height={80} />
                  <YAxis tick={{ fill: '#aaa' }} />
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                  <Bar dataKey="value" fill="#0088FE" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {activeTab === 'seismic' && (
          <div className="grid">
            <div className="card wide">
              <h3>🌍 Global Seismic Activity (Last 24h)</h3>
              <MapContainer center={[20, 0]} zoom={2} style={{ height: '600px', width: '100%' }}>
                <TileLayer url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png" />
                {earthquakes.map((q: any, i: number) => {
                  const coords = q.geometry?.coordinates;
                  const mag = q.properties?.mag || 1;
                  return coords && (
                    <CircleMarker key={i} center={[coords[1], coords[0]]} radius={Math.max(5, mag * 3)}
                      pathOptions={{ color: mag >= 5 ? '#ff0000' : mag >= 3 ? '#ff8800' : '#ffff00', fillOpacity: 0.6 }}>
                      <Popup>
                        <strong>M{mag.toFixed(1)}</strong><br />
                        {q.properties?.place}<br />
                        Depth: {coords[2]}km<br />
                        {new Date(q.properties?.time).toLocaleString()}
                      </Popup>
                    </CircleMarker>
                  );
                })}
              </MapContainer>
            </div>
            <div className="card">
              <h3>📊 Magnitude Distribution</h3>
              <ResponsiveContainer width="100%" height={350}>
                <PieChart>
                  <Pie data={quakeChartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={120} label>
                    {quakeChartData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h3>⚠️ Significant Earthquakes (30 days)</h3>
              <div className="list">
                {significantQuakes.slice(0, 10).map((q: any, i: number) => (
                  <div key={i} className="list-item">
                    <span className={`mag mag-${Math.floor(q.properties?.mag || 0)}`}>M{q.properties?.mag?.toFixed(1)}</span>
                    <span className="place">{q.properties?.place}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>🚨 GDACS Disaster Alerts</h3>
              <div className="list">
                {gdacsDisasters.slice(0, 8).map((d: any, i: number) => (
                  <div key={i} className="list-item disaster-item">
                    <span className="disaster-type">{d.properties?.eventtype}</span>
                    <span className="disaster-name">{d.properties?.name}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'weather' && (
          <div className="grid">
            <div className="card">
              <h3>⛈️ NWS Severe Weather Alerts ({weatherAlerts.length})</h3>
              <div className="list tall">
                {weatherAlerts.slice(0, 15).map((a: any, i: number) => (
                  <div key={i} className="list-item alert-item">
                    <span className={`alert-severity ${a.properties?.severity?.toLowerCase()}`}>{a.properties?.severity}</span>
                    <div className="alert-details">
                      <span className="alert-event">{a.properties?.event}</span>
                      <span className="alert-area">{a.properties?.areaDesc?.slice(0, 80)}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>🌡️ Global Weather Conditions</h3>
              <div className="weather-detail-grid">
                {globalWeather.map((w: any, i: number) => (
                  <div key={i} className="weather-detail-item">
                    <div className="weather-header">{w.city}</div>
                    <div className="weather-main">{w.current_weather?.temperature}°C</div>
                    <div className="weather-sub">
                      Wind: {w.current_weather?.windspeed} km/h<br/>
                      Direction: {w.current_weather?.winddirection}°
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>🌬️ Air Quality Index</h3>
              <ResponsiveContainer width="100%" height={350}>
                <BarChart data={airQuality.map((a: any) => ({ city: a.city, aqi: a.aqi }))}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                  <XAxis dataKey="city" tick={{ fill: '#aaa', fontSize: 11 }} />
                  <YAxis tick={{ fill: '#aaa' }} />
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                  <Bar dataKey="aqi" fill="#58a6ff">
                    {airQuality.map((a: any, i: number) => (
                      <Cell key={i} fill={a.aqi < 50 ? '#00C49F' : a.aqi < 100 ? '#FFBB28' : a.aqi < 150 ? '#FF8042' : '#ff0000'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {activeTab === 'space' && (
          <div className="grid">
            <div className="card">
              <h3>☀️ Space Weather (Kp Index)</h3>
              <ResponsiveContainer width="100%" height={350}>
                <AreaChart data={kpData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                  <XAxis dataKey="time" tick={{ fill: '#aaa', fontSize: 8 }} />
                  <YAxis domain={[0, 9]} tick={{ fill: '#aaa' }} />
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                  <Area type="monotone" dataKey="kp" stroke="#8884d8" fill="#8884d8" fillOpacity={0.3} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h3>🔥 Solar X-Ray Flux</h3>
              <ResponsiveContainer width="100%" height={350}>
                <LineChart data={solarData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                  <XAxis dataKey="time" tick={{ fill: '#aaa', fontSize: 8 }} />
                  <YAxis tick={{ fill: '#aaa' }} scale="log" domain={['auto', 'auto']} />
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                  <Line type="monotone" dataKey="flux" stroke="#FF8042" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h3>☄️ Near-Earth Asteroids ({asteroids.length})</h3>
              <div className="list">
                {asteroids.slice(0, 10).map((a: any, i: number) => (
                  <div key={i} className="list-item">
                    <span className="asteroid-name">{a[0] || 'Unknown'}</span>
                    <span className="asteroid-dist">{a[4] ? `${parseFloat(a[4]).toFixed(4)} AU` : 'N/A'}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>🚀 Upcoming Launches</h3>
              <div className="list">
                {spaceLaunches.slice(0, 8).map((l: any, i: number) => (
                  <div key={i} className="list-item launch-item">
                    <span className="launch-date">{new Date(l.net).toLocaleDateString()}</span>
                    <span className="launch-name">{l.name?.slice(0, 50)}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>🛰️ Active Satellites ({satellites.length})</h3>
              <div className="list">
                {satellites.slice(0, 12).map((s: any, i: number) => (
                  <div key={i} className="list-item">
                    <span className="sat-name">{s.OBJECT_NAME || 'Unknown'}</span>
                    <span className="sat-id">{s.NORAD_CAT_ID}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>🛸 ISS Position</h3>
              {issPosition ? (
                <div className="iss-info">
                  <div className="iss-coords">
                    <div>Latitude: <strong>{parseFloat(issPosition.latitude).toFixed(4)}°</strong></div>
                    <div>Longitude: <strong>{parseFloat(issPosition.longitude).toFixed(4)}°</strong></div>
                  </div>
                  <MapContainer center={[parseFloat(issPosition.latitude), parseFloat(issPosition.longitude)]} zoom={3} style={{ height: '200px', width: '100%' }}>
                    <TileLayer url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png" />
                    <CircleMarker center={[parseFloat(issPosition.latitude), parseFloat(issPosition.longitude)]} radius={8} pathOptions={{ color: '#FFD700', fillOpacity: 1 }} />
                  </MapContainer>
                </div>
              ) : <p>ISS data unavailable</p>}
            </div>
          </div>
        )}

        {activeTab === 'threats' && (
          <div className="grid">
            <div className="card">
              <h3>🛡️ Threat Intelligence Summary</h3>
              <div className="threat-summary">
                <div className="threat-stat"><span className="threat-count">{threatIpsum.count || 0}</span><span className="threat-source">IPSUM IPs</span></div>
                <div className="threat-stat"><span className="threat-count">{threatFeodo.count || 0}</span><span className="threat-source">Feodo Botnet</span></div>
                <div className="threat-stat"><span className="threat-count">{threatSSLBL.count || 0}</span><span className="threat-source">SSL Blacklist</span></div>
                <div className="threat-stat"><span className="threat-count">{threatURLhaus.count || 0}</span><span className="threat-source">URLhaus</span></div>
                <div className="threat-stat"><span className="threat-count">{threatOpenPhish.count || 0}</span><span className="threat-source">OpenPhish</span></div>
              </div>
            </div>
            <div className="card">
              <h3>🎯 Threat Distribution</h3>
              <ResponsiveContainer width="100%" height={350}>
                <PieChart>
                  <Pie data={[
                    { name: 'IPSUM', value: threatIpsum.count || 0 },
                    { name: 'Feodo', value: threatFeodo.count || 0 },
                    { name: 'SSLBL', value: threatSSLBL.count || 0 },
                    { name: 'URLhaus', value: threatURLhaus.count || 0 },
                    { name: 'OpenPhish', value: threatOpenPhish.count || 0 },
                  ]} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={120} label>
                    {[0,1,2,3,4].map(i => <Cell key={i} fill={COLORS[i]} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h3>🔴 Malicious IPs (Sample)</h3>
              <div className="list tall">
                {(threatIpsum.ips || []).slice(0, 20).map((ip: string, i: number) => (
                  <div key={i} className="list-item ip-item">
                    <code className="ip-address">{ip}</code>
                    <span className="ip-source">ipsum</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>🔗 Malware URLs (Recent)</h3>
              <div className="list tall">
                {(threatURLhaus.urls || []).slice(0, 10).map((u: any, i: number) => (
                  <div key={i} className="list-item url-item">
                    <span className="url-threat">{u.threat || 'malware'}</span>
                    <code className="url-text">{u.url?.slice(0, 60)}</code>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>🎣 Phishing URLs</h3>
              <div className="list tall">
                {(threatOpenPhish.urls || []).slice(0, 10).map((url: string, i: number) => (
                  <div key={i} className="list-item url-item">
                    <span className="url-threat">phishing</span>
                    <code className="url-text">{url?.slice(0, 60)}</code>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>💀 Ransomware Activity</h3>
              <div className="list">
                {(Array.isArray(threatRansomware) ? threatRansomware : []).slice(0, 10).map((r: any, i: number) => (
                  <div key={i} className="list-item ransomware-item">
                    <span className="ransomware-group">{r.group_name}</span>
                    <span className="ransomware-date">{r.discovered?.slice(0, 10)}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'vulnerabilities' && (
          <div className="grid">
            <div className="card wide">
              <h3>🛡️ CISA Known Exploited Vulnerabilities ({cisaKev.length})</h3>
              <div className="list tall">
                {cisaKev.slice(0, 25).map((v: any, i: number) => (
                  <div key={i} className="list-item">
                    <code className="ip-address">{v.cveID}</code>
                    <span className="currency-code">{v.vendorProject}</span>
                    <span className="place">{v.product?.slice(0, 40)}</span>
                    {v.knownRansomwareCampaignUse === 'Known' && <span className="severity-badge critical">Ransomware</span>}
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>📊 Top Vendors by CVE Count</h3>
              <ResponsiveContainer width="100%" height={380}>
                <BarChart data={vulnVendorChart} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                  <XAxis type="number" tick={{ fill: '#aaa' }} />
                  <YAxis dataKey="name" type="category" tick={{ fill: '#aaa', fontSize: 11 }} width={100} />
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                  <Bar dataKey="value" fill="#ff4444" />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h3>💀 Ransomware-Linked CVEs</h3>
              <div className="fear-greed">
                <div className="fg-main">
                  <div className="fg-value fg-extreme-fear">{ransomwareCount}</div>
                  <div className="fg-label">of {cisaKev.length} CVEs linked to ransomware</div>
                </div>
              </div>
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie data={[
                    { name: 'Ransomware', value: ransomwareCount },
                    { name: 'Other', value: cisaKev.length - ransomwareCount },
                  ]} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                    <Cell fill="#ff4444" />
                    <Cell fill="#00C49F" />
                  </Pie>
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h3>🔒 GitHub Security Advisories ({githubAdvisories.length})</h3>
              <div className="list tall">
                {githubAdvisories.slice(0, 15).map((a: any, i: number) => (
                  <div key={i} className="list-item">
                    <span className={`severity-badge ${(a.severity || 'unknown').toLowerCase()}`}>{a.severity || 'N/A'}</span>
                    <span className="place">{(a.summary || a.ghsa_id || 'Advisory')?.slice(0, 80)}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'news' && (
          <div className="grid">
            <div className="card wide">
              <h3>📰 Security News Headlines ({securityNews.length})</h3>
              <div className="list tall">
                {securityNews.slice(0, 30).map((n: any, i: number) => (
                  <div key={i} className="list-item">
                    <span className="currency-code">{(n.channel || '').toUpperCase()}</span>
                    <span className="place">{n.title?.slice(0, 120)}</span>
                    {n.published && <span className="sat-id">{n.published?.slice(0, 10)}</span>}
                  </div>
                ))}
              </div>
            </div>
            {Object.entries(newsByChannel).map(([channel, items]: [string, any]) => (
              <div key={channel} className="card">
                <h3>📡 {channel.toUpperCase()} ({(items as any[]).length})</h3>
                <div className="list">
                  {(items as any[]).slice(0, 15).map((n: any, i: number) => (
                    <div key={i} className="list-item">
                      <span className="place">{n.title?.slice(0, 100)}</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
            <div className="card">
              <h3>📊 EPSS Top Exploit Predictions</h3>
              <div className="list tall">
                {epssScores.slice(0, 15).map((e: any, i: number) => (
                  <div key={i} className="list-item">
                    <code className="ip-address">{e.cve}</code>
                    <span className="crypto-price">{(parseFloat(e.epss || 0) * 100).toFixed(1)}%</span>
                    <span className="sat-id">percentile: {(parseFloat(e.percentile || 0) * 100).toFixed(0)}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'markets' && (
          <div className="grid">
            <div className="card">
              <h3>₿ Cryptocurrency Prices</h3>
              <div className="crypto-grid">
                {Object.entries(cryptoPrices).map(([coin, info]: [string, any]) => (
                  <div key={coin} className="crypto-item">
                    <span className="crypto-name">{coin.toUpperCase()}</span>
                    <span className="crypto-price">${info?.usd?.toLocaleString() || 'N/A'}</span>
                    <span className={`crypto-change ${(info?.usd_24h_change || 0) >= 0 ? 'up' : 'down'}`}>
                      {(info?.usd_24h_change || 0) >= 0 ? '▲' : '▼'} {Math.abs(info?.usd_24h_change || 0).toFixed(2)}%
                    </span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>😨 Fear & Greed Index</h3>
              <div className="fear-greed">
                {fearGreed.slice(0, 1).map((f: any, i: number) => (
                  <div key={i} className="fg-main">
                    <div className={`fg-value fg-${f.value_classification?.toLowerCase().replace(' ', '-')}`}>{f.value}</div>
                    <div className="fg-label">{f.value_classification}</div>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>💱 Currency Rates (USD)</h3>
              <div className="list">
                {Object.entries(currencyRates).slice(0, 15).map(([currency, rate]) => (
                  <div key={currency} className="list-item">
                    <span className="currency-code">{currency}</span>
                    <span className="currency-rate">{typeof rate === 'number' ? rate.toFixed(4) : String(rate)}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'intel' && (
          <div className="grid">
            <div className="card">
              <h3>🗺️ Countries by Region</h3>
              <ResponsiveContainer width="100%" height={380}>
                <PieChart>
                  <Pie data={regionChartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={130} label>
                    {regionChartData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h3>👑 World Leaders</h3>
              <div className="list tall">
                {(data.World_Leaders?.results?.bindings || []).slice(0, 15).map((item: any, i: number) => (
                  <div key={i} className="list-item">
                    <span className="country">{item.countryLabel?.value}</span>
                    <span className="leader">{item.headLabel?.value}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card wide">
              <h3>📡 Data Source Status ({sourceCount} sources)</h3>
              <div className="status-grid">
                {Object.entries(data).filter(([k]) => !k.startsWith('_')).map(([key, val]) => (
                  <div key={key} className={`status-item ${val && typeof val === 'object' && !('error' in val) ? 'ok' : 'fail'}`}>
                    <span className="status-dot"></span>
                    <span>{key.replace(/_/g, ' ')}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'ai-security' && (
          <div className="grid">
            <div className="card wide">
              <h3>🛡️ OWASP LLM Top 10 (2025)</h3>
              <div className="owasp-grid">
                {(data.OWASP_LLM_Top10?.risks || []).map((risk: any, i: number) => (
                  <div key={i} className={`owasp-item severity-${risk.severity?.toLowerCase()}`}>
                    <div className="owasp-header">
                      <span className="owasp-id">{risk.id}</span>
                      <span className={`severity-badge ${risk.severity?.toLowerCase()}`}>{risk.severity}</span>
                    </div>
                    <h4>{risk.name}</h4>
                    <p className="owasp-desc">{risk.description}</p>
                    <div className="owasp-mitigations">
                      {(risk.mitigations || []).map((m: string, j: number) => (
                        <span key={j} className="mitigation-tag">{m}</span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>📊 Risk Severity Distribution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={(() => {
                      const risks = data.OWASP_LLM_Top10?.risks || [];
                      const counts: Record<string, number> = {};
                      risks.forEach((r: any) => { counts[r.severity] = (counts[r.severity] || 0) + 1; });
                      return Object.entries(counts).map(([name, value]) => ({ name, value }));
                    })()}
                    dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100} label
                  >
                    <Cell fill="#ff4444" />
                    <Cell fill="#ff8c00" />
                    <Cell fill="#ffd700" />
                  </Pie>
                  <Tooltip contentStyle={{ background: '#1a1a2e', border: 'none' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h3>🔗 AI Security Frameworks</h3>
              <div className="list tall">
                {(data.AI_Threat_Intel?.frameworks || []).map((fw: any, i: number) => (
                  <div key={i} className="list-item">
                    <span className="fw-name">{fw.name}</span>
                    <span className="fw-focus">{fw.focus}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>

      <footer className="footer">
        <span>Data: {lastUpdate?.toLocaleString() || 'N/A'}</span>
        <span>{sourceCount} sources | {totalThreats} threats</span>
      </footer>
    </div>
  );
}

export default App;