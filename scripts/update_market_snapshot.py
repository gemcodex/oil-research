#!/usr/bin/env python3
"""Fetch latest Oil & Gas stock prices, market caps, energy commodities, and FX rates
into data/market-snapshot.json."""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_FILE = ROOT / "data" / "market-snapshot.json"

QT_SYMBOLS = [
    "hk00883", "sh600938", "hk00857", "sh601857", "hk00386", "sh600028",
    "usXOM", "usCVX", "usCOP", "usOXY", "usPBR", "hk00700",
    "hf_OIL", "hf_CL", "hf_NG",
]

YAHOO_FALLBACKS = {}


def fetch_fx() -> dict:
    fx = {
        "USD_HKD": 7.78,
        "USD_CNY": 7.14,
        "CNY_HKD": 1.09,
        "USD_KRW": 1395.0,
        "AUD_USD": 0.665,
        "USD_TWD": 32.4,
    }
    try:
        req = urllib.request.Request(
            "https://open.er-api.com/v6/latest/USD",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(req, timeout=8) as r:
            d = json.loads(r.read().decode("utf-8"))
            rates = d.get("rates", {})
            if rates.get("HKD"):
                fx["USD_HKD"] = round(float(rates["HKD"]), 4)
            if rates.get("CNY"):
                fx["USD_CNY"] = round(float(rates["CNY"]), 4)
            if rates.get("HKD") and rates.get("CNY"):
                fx["CNY_HKD"] = round(float(rates["HKD"]) / float(rates["CNY"]), 4)
            if rates.get("KRW"):
                fx["USD_KRW"] = round(float(rates["KRW"]), 2)
            if rates.get("AUD"):
                fx["AUD_USD"] = round(1.0 / float(rates["AUD"]), 4)
            if rates.get("TWD"):
                fx["USD_TWD"] = round(float(rates["TWD"]), 3)
    except Exception as exc:
        print("[warn] FX fetch fallback:", exc)
    return fx


def fetch_qt_quotes() -> tuple[dict, dict]:
    equities = {}
    commodities = {}
    chunk = 35
    for i in range(0, len(QT_SYMBOLS), chunk):
        batch = ",".join(QT_SYMBOLS[i : i + chunk])
        url = f"https://qt.gtimg.cn/q={batch}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                raw = r.read().decode("gbk", errors="replace")
            for line in raw.strip().splitlines():
                if "=" not in line:
                    continue
                k, v = line.split("=", 1)
                sym = k.strip().replace("v_", "")
                body = v.strip().strip('";')
                if not body:
                    continue
                if sym.startswith("hf_"):
                    parts = body.split(",")
                    price = float(parts[0]) if parts[0] else 0.0
                    prev = float(parts[7]) if len(parts) > 7 and parts[7] else price
                    chg_pct = ((price - prev) / prev * 100.0) if prev else 0.0
                    commodities[sym] = {
                        "price": price,
                        "prevClose": prev,
                        "changePct": round(chg_pct, 2),
                        "time": f"{parts[12]} {parts[6]}".strip() if len(parts) > 12 else "",
                        "name": parts[13] if len(parts) > 13 else sym,
                    }
                else:
                    parts = body.split("~")
                    if len(parts) < 46:
                        continue
                    price = float(parts[3] or 0)
                    if price <= 0:
                        continue
                    prev = float(parts[4] or price)
                    chg_pct = float(parts[32] or 0)
                    float_yi = float(parts[44]) if parts[44] else None
                    total_yi = float(parts[45]) if parts[45] else float_yi
                    curr = "CNY" if sym.startswith("sh") or sym.startswith("sz") else (
                        "USD" if sym.startswith("us") else (parts[-3] if len(parts) >= 3 and parts[-3] in ("HKD", "CNY", "USD") else "HKD")
                    )
                    equities[sym] = {
                        "name": parts[1],
                        "code": parts[2],
                        "price": price,
                        "prevClose": prev,
                        "changePct": chg_pct,
                        "floatMktCapYi": float_yi,
                        "totalMktCapYi": total_yi,
                        "currency": curr,
                        "time": parts[30],
                    }
        except Exception as exc:
            print(f"[warn] QT batch failed ({batch[:30]}...):", exc)
    return equities, commodities


def fetch_yahoo_quotes() -> dict:
    return {}


def main() -> None:
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    fx = fetch_fx()
    equities, commodities = fetch_qt_quotes()
    intl = fetch_yahoo_quotes()
    hkt = timezone(timedelta(hours=8))
    payload = {
        "updatedAtHkt": datetime.now(hkt).strftime("%Y-%m-%d %H:%M:%S HKT"),
        "fx": fx,
        "commodities": commodities,
        "equities": equities,
        "intl": intl,
    }
    OUT_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] Wrote {OUT_FILE} ({len(equities)} QT equities, {len(commodities)} commodities, {len(intl)} intl)")


if __name__ == "__main__":
    main()
