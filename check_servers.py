import os, json, urllib.request

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]
BASE = "https://metaforge.app" + "/api/rob-run/servers"
STATE_FILE = "seen_servers.json"

MODOS = [
    ("first-timers", "Novatos"),
    ("veterans", "Veteranos")
]

try:
    with open(STATE_FILE, "r") as f:
        seen = set(json.load(f))
except FileNotFoundError:
    seen = set()

new_servers = []
current_ids = set(seen)

for tipo_api, etiqueta in MODOS:
    url = f"{BASE}?region=na&type={tipo_api}&sort=age&desc=0"
    req = urllib.request.Request(url, headers={"User-Agent": "RobRunMonitor/1.0"})
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode())
        
    servers = data if isinstance(data, list) else data.get("servers", data.get("data", []))
    
    for s in servers:
        sid = f"{tipo_api}_{s.get('id') or s.get('name')}"
        current_ids.add(sid)
        if sid not in seen:
            new_servers.append((etiqueta, s))

# Si es la primera carga masiva (más de 15 servers nuevos de golpe), solo guarda en memoria sin spamear
if seen and 0 < len(new_servers) <= 15:
    lineas = ["🚨 **¡Nuevos servidores abiertos en North America (ROB RUN)!**\n"]
    for etiqueta, s in new_servers:
        sid_num = s.get("id", "")
        nombre = s.get("name", "Sin nombre")
        poblacion = s.get("population", "Low")
        lineas.append(f"• **[{etiqueta}]** `US {sid_num}` — **{nombre}** (Población: {poblacion})")
        
    msg = {"content": "\n".join(lineas)[:1950]}
    post_req = urllib.request.Request(
        WEBHOOK_URL,
        data=json.dumps(msg).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "RobRunMonitor/1.0"}
    )
    urllib.request.urlopen(post_req)

with open(STATE_FILE, "w") as f:
    json.dump(list(current_ids), f)

