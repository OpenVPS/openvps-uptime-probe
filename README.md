# openvps-uptime-probe

فاحص بسيط لتوفر الخدمات: يفحص روابط HTTP(S) ومنافذ TCP من ملف إعداد، ويطبع حالة كل هدف، ويرجع كود خروج 1 لو أي هدف واقع. بايثون 3 بدون أي مكتبات.

A tiny uptime checker. Pure Python 3, no dependencies. Checks HTTP(S) URLs and TCP ports from a JSON file, prints one line per target, exits with code 1 if anything is down. Optional webhook alert.

## التثبيت / Install

```bash
git clone https://github.com/OpenVPS/openvps-uptime-probe.git
cd openvps-uptime-probe
cp config.example.json config.json
```

## الاستخدام / Usage

```bash
python3 probe.py config.json
```

مثال على المخرجات / Example output:

```
UP   https://openvps.dev HTTP 200 (143 ms)
UP   example.com:443 TCP open (38 ms)
```

## التشغيل كل دقيقة / Run every minute with cron

```bash
* * * * * cd /opt/openvps-uptime-probe && python3 probe.py config.json
```

## الإعداد / Config

- `timeout`: مهلة كل فحص بالثواني / per-check timeout in seconds.
- `webhook`: رابط اختياري يستقبل `{"text": "DOWN: ..."}` بـ POST / optional URL that receives a JSON POST when a target is down.
- `targets`: قائمة أهداف، `{"url": ...}` أو `{"type": "tcp", "host": ..., "port": ...}`.

## الترخيص / License

MIT
