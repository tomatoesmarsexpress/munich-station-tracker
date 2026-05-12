import urequests
import ujson
import time

BASE_URL = "https://www.mvg.de/api/bgw-pt/v3"

def ascii_safe(text):
    """Replace German umlauts with ASCII equivalents so oled.text() doesn't crash."""
    replacements = {
        '\xe4': 'ae',  # ä
        '\xf6': 'oe',  # ö
        '\xfc': 'ue',  # ü
        '\xc4': 'Ae',  # Ä
        '\xd6': 'Oe',  # Ö
        '\xdc': 'Ue',  # Ü
        '\xdf': 'ss',  # ß
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

def get_departures(station_id, limit=4):
    """
    Fetch next departures for a given MVG station_id.
    Returns list of dicts: [{line, destination, minutes, type, cancelled}]
    """
    url = "{}/departures?globalId={}&limit={}&offsetInMinutes=0".format(
        BASE_URL, station_id, limit
    )
    headers = {
        "Accept": "application/json",
        "User-Agent": "MicroPython-PicoW"
    }

    try:
        response = urequests.get(url, headers=headers)
        if response.status_code != 200:
            print("API error:", response.status_code)
            response.close()
            return []

        data = ujson.loads(response.text)
        response.close()

        # MVG times are Unix epoch ms (UTC). time.time() must be real UTC (see NTP in wifi.py).
        now_ms = int(time.time() * 1000)

        departures = []
        for d in data:
            dep_ms = d.get("realtimeDepartureTime") or d.get("plannedDepartureTime", 0)
            diff_ms = dep_ms - now_ms
            # Truncation int(diff/60000) often reads "one minute short" vs station clocks;
            # round to nearest whole minute (same ballpark as many passenger apps).
            if diff_ms <= 0:
                minutes = 0
            else:
                minutes = (diff_ms + 30000) // 60000
            departures.append({
                "line": ascii_safe(d.get("label", "?")),
                "destination": ascii_safe(d.get("destination", "?")),
                "minutes": minutes,
                "type": d.get("transportType", "?"),
                "cancelled": d.get("cancelled", False),
            })
        return departures

    except Exception as e:
        print("Error fetching departures:", e)
        return []