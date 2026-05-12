import time
import json
import wifi
import train_api
import display

# --- Load config ---
try:
    with open('config.json', 'r') as f:
        config = json.load(f)
except OSError:
    display.show_message("config.json", "not found!")
    raise

# --- Connect to WiFi ---
display.show_message("Connecting...", config['ssid'])
if not wifi.connect():
    display.show_message("WiFi failed!", "Check config.json")
    raise RuntimeError("WiFi connection failed")

display.show_message("Connected!", "Fetching trains..")

# --- Main loop ---
while True:
    try:
        departures = train_api.get_departures(config['station_id'], limit=10)

        # Filter to U-Bahn only
        ubahn = [d for d in departures if d['type'] == 'UBAHN']

        # Find next train in each direction
        fz = next((d for d in ubahn if 'Forschungszentrum' in d['destination']), None)
        m  = next((d for d in ubahn if 'Klinikum' in d['destination']), None)

        fz_minutes = fz['minutes'] if fz else None
        m_minutes  = m['minutes']  if m  else None

        print("FZ ->", fz_minutes, "| M ->", m_minutes)
        display.show_ubahn(fz_minutes, m_minutes)

    except Exception as e:
        print("Error:", e)
        display.show_message("Error!", str(e)[:16])

    time.sleep(config.get('poll_seconds', 60))