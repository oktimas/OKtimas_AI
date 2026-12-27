import time
import traceback

try:
    from brain.web_dashboard import start_dashboard
    start_dashboard(open_browser=False)
    while True:
        time.sleep(3600)
except Exception:
    with open("brain/dashboard_run_err.txt", "w", encoding="utf-8") as f:
        f.write(traceback.format_exc())
