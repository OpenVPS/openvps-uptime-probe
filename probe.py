#!/usr/bin/env python3
"""openvps-uptime-probe: tiny uptime checker. Pure Python 3, no dependencies.

Checks HTTP(S) URLs and TCP ports from a JSON config, prints one line per
target, and exits with code 1 if any target is down. Optional webhook alert.
"""
import json
import socket
import sys
import time
import urllib.request
import urllib.error


def check_http(url, timeout):
    start = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "openvps-uptime-probe/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ok = 200 <= resp.status < 400
            return ok, "HTTP %d" % resp.status, time.time() - start
    except urllib.error.HTTPError as e:
        return False, "HTTP %d" % e.code, time.time() - start
    except Exception as e:
        return False, type(e).__name__, time.time() - start


def check_tcp(host, port, timeout):
    start = time.time()
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True, "TCP open", time.time() - start
    except Exception as e:
        return False, type(e).__name__, time.time() - start


def send_webhook(url, text):
    data = json.dumps({"text": text}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=10).read()
    except Exception as e:
        print("webhook failed: %s" % type(e).__name__, file=sys.stderr)


def main(path):
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    timeout = cfg.get("timeout", 5)
    down = []
    for t in cfg.get("targets", []):
        if t.get("type") == "tcp":
            name = "%s:%s" % (t["host"], t["port"])
            ok, info, dur = check_tcp(t["host"], t["port"], timeout)
        else:
            name = t["url"]
            ok, info, dur = check_http(t["url"], timeout)
        print("%s %s %s (%.0f ms)" % ("UP  " if ok else "DOWN", name, info, dur * 1000))
        if not ok:
            down.append(name)
    if down and cfg.get("webhook"):
        send_webhook(cfg["webhook"], "DOWN: " + ", ".join(down))
    return 1 if down else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "config.json"))
