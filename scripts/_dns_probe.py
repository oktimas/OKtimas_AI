import socket
import time

s = time.time()
try:
    print("DNS:", socket.gethostbyname("raw.githubusercontent.com"),
          round(time.time() - s, 2), "s")
except Exception as exc:  # noqa: BLE001
    print("DNS FAIL:", exc, round(time.time() - s, 2), "s")

s = time.time()
try:
    ip = socket.gethostbyname("github.com")
    print("DNS github:", ip, round(time.time() - s, 2), "s")
except Exception as exc:  # noqa: BLE001
    print("DNS github FAIL:", exc, round(time.time() - s, 2), "s")
