import os, json, urllib.request

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]
API_URL = "https://metaforge.app/api/rob-run/servers?region=na"
STATE_FILE = "seen_servers.json"

req = urllib.request.Request(API_URL, headers={"User-Agent": "RobRunMonitor/1.0"})
with urllib.request.urlopen(req) as res:
    data = json.loads(res.read().decode())

servers = data if isinstance(data, list) else data.get("servers", data.get("data", []))

try:
    with open(STATE_FILE, "r") as f:
        seen = set(json.load(f))
except FileNotFoundError:
    seen = set()

new_servers = []
current_ids = set()

for s in servers:
    sid = str(s.get("id") or s.get("name"))
    current_ids.add(sid)
    
    # Filtra solo los servidores de North America (region 'na' o prefijo 'US')
    region = str(s.get("region", "")).lower()
    if sid not in seen and (region in ("na", "us", "north america") or "us" in sid.lower()):
        new_servers.append(s)

if seen and new_servers:
    for s in new_servers:
        nombre = s.get("name", "Sin nombre")
        poblacion = s.get("population", "Low")
        msg = {
            "content": f"🚨 **¡Nuevo servidor abierto en North America (ROB RUN)!**\n"
                       f"**ID:** `US {s.get('id', '')}`\n"
                       f"**Nombre:** {nombre}\n"
                       f"**Población:** {poblacion}"
        }
        post_req = urllib.request.Request(
            WEBHOOK_URL,
            data=json.dumps(msg).encode(),
            headers={"Content-Type": "application/json", "User-Agent": "RobRunMonitor/1.0"}
        )
        urllib.request.urlopen(post_req)

with open(STATE_FILE, "w") as f:
    json.dump(list(current_ids), f)
