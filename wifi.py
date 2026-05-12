import network
import time
import json
import utils

try:
    import ntptime
except ImportError:
    ntptime = None


def _sync_ntp(max_retries=5):
    """Set RTC from NTP. Without this, time.time() is wrong and train minutes explode."""
    if ntptime is None:
        print("ntptime missing; train times will be wrong.")
        return False
    for i in range(max_retries):
        try:
            ntptime.settime()
            print("NTP OK:", time.localtime())
            return True
        except OSError as e:
            print("NTP attempt {} failed: {}".format(i + 1, e))
            time.sleep(2)
    return False


def connect():
    # 1. get config
    config = utils.get_config()
    
    # Check if config is None before proceeding
    if config is None:
        print("Failed to load configuration. Aborting connection.")
        return False
    
    
    ssid = config['ssid']
    password = config['password']

    # 2. Initialize the Wi-Fi chip
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    # CYW43: disable Wi-Fi power save — avoids flaky connects / drops on many routers
    try:
        wlan.config(pm=0xA11140)
    except (ValueError, OSError):
        pass

    # Clear stale session so connect() is reliable after soft reboot / retry
    try:
        wlan.disconnect()
    except OSError:
        pass
    time.sleep_ms(200)

    print('Connecting to {}...'.format(ssid))
    wlan.connect(ssid, password)

    # 3. Wait for connection (up to ~45 s — some APs/DHCP are slow)
    max_wait = 45
    while max_wait > 0:
        if wlan.isconnected():
            break
        max_wait -= 1
        print('Waiting for connection... status={}'.format(wlan.status()))
        time.sleep(1)

    # 4. Check if we succeeded
    if wlan.isconnected():
        status = wlan.ifconfig()
        print('Connected! IP Address:', status[0])
        _sync_ntp()
        return True

    st = wlan.status()
    print('Connection failed. wlan.status()=', st)
    if st == network.STAT_WRONG_PASSWORD:
        print('Wrong Wi-Fi password (or WPA enterprise / unsupported).')
    elif st == network.STAT_NO_AP_FOUND:
        print('SSID not found — Pico W needs 2.4 GHz; check SSID spelling.')
    elif st == network.STAT_CONNECT_FAIL:
        print('Association failed — router rejected or out of range.')
    else:
        print('Check credentials and router; try power-cycling the router.')
    return False

# This allows you to test the file by running it directly
if __name__ == "__main__":
    connect()