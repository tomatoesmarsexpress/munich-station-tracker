import json

def get_config():
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except OSError:
        print("Error: config.json file not found on device.")
    except ValueError:
        print("Error: config.json contains invalid JSON formatting.")
    except Exception as e:
        print("An unexpected error occurred: {}".format(e))
    return None