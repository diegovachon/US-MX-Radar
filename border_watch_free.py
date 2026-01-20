import requests
import time
from shapely.geometry import Point, LineString

# --- CONFIGURATION ---
NTFY_TOPIC = "montreal_border_watch_99"  # <--- REPLACE THIS with your unique topic
CHECK_INTERVAL = 15 

# US-Mexico Border Approximation
BORDER_COORDS = [
    (-117.12776, 32.534156), (-114.71970, 32.718654), 
    (-106.46083, 31.758957), (-99.507446, 27.505720), 
    (-97.140884, 25.888746)
]
BORDER_LINE = LineString(BORDER_COORDS)

flight_history = {}

def send_alert(message):
    """Sends a push notification to your phone via ntfy.sh"""
    try:
        requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}", 
            data=message.encode('utf-8'),
            headers={"Title": "Border Crossing Alert", "Priority": "high"}
        )
    except Exception as e:
        print(f"Failed to send alert: {e}")

def get_military_traffic():
    try:
        response = requests.get("https://api.airplanes.live/v2/mil", timeout=5)
        if response.status_code == 200:
            return response.json().get('ac', [])
    except:
        pass
    return []

def check_crossing(flight):
    hex_code = flight.get('hex', '').lower()
    
    # FILTER: Only track US Aircraft
    # US ICAO hex codes generally start with 'a' (e.g., AE01D5)
    if not hex_code.startswith('a'):
        return

    lat = flight.get('lat')
    lon = flight.get('lon')
    
    if not lat or not lon:
        return

    current_point = Point(lon, lat)

    if hex_code in flight_history:
        previous_point = flight_history[hex_code]
        path = LineString([previous_point, current_point])
        
        if path.intersects(BORDER_LINE):
            # Determine direction
            direction = "SOUTH (Entering Mexico)" if previous_point.y > current_point.y else "NORTH (Entering US)"
            
            # Build the alert
            aircraft_type = flight.get('t', 'Unknown Type')
            callsign = flight.get('flight', 'NoCallsign').strip()
            msg = f"US Aircraft {callsign} ({aircraft_type}) crossing {direction}."
            
            print(f"🚨 {msg}")
            send_alert(msg) # <--- Trigger the phone notification

    flight_history[hex_code] = current_point

# --- MAIN LOOP ---
print(f"📡 Monitoring for US Military traffic. Alerts sent to: {NTFY_TOPIC}")
while True:
    flights = get_military_traffic()
    for flight in flights:
        check_crossing(flight)
    time.sleep(CHECK_INTERVAL)