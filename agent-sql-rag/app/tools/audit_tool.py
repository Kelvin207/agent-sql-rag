from datetime import datetime
def log_event(**kwargs):
    print({"ts": datetime.utcnow().isoformat(), **kwargs})
