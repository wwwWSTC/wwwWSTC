#!/usr/bin/env python3
"""Fetch gold price trend data and suggest buy/sell/hold.

Data source: Stooq (XAUUSD daily). No API key required.
"""
from __future__ import annotations

import csv
import statistics
import sys
from dataclasses import dataclass
from datetime import datetime
from typing import List, Tuple
from urllib.error import URLError
from urllib.request import urlopen

STOOQ_URL = "https://stooq.com/q/d/l/?s=xauusd&i=d"


@dataclass
class PricePoint:
    date: datetime
    close: float


def fetch_prices() -> List[PricePoint]:
    try:
        with urlopen(STOOQ_URL, timeout=20) as response:
            content = response.read().decode("utf-8")
    except URLError as exc:
        raise SystemExit(f"Failed to fetch data: {exc}") from exc

    rows = list(csv.DictReader(content.splitlines()))
    points: List[PricePoint] = []
    for row in rows:
        if not row.get("Date") or not row.get("Close"):
            continue
        try:
            date = datetime.strptime(row["Date"], "%Y-%m-%d")
            close = float(row["Close"])
        except ValueError:
            continue
        points.append(PricePoint(date=date, close=close))

    if not points:
        raise SystemExit("No price data available from source.")

    return points


def moving_average(values: List[float], window: int) -> List[float]:
    if len(values) < window:
        raise ValueError("Not enough data for moving average.")
    return [statistics.mean(values[i - window : i]) for i in range(window, len(values) + 1)]


def analyze(points: List[PricePoint], short_window: int = 5, long_window: int = 20) -> Tuple[str, str]:
    closes = [point.close for point in points]
    if len(closes) < long_window:
        raise SystemExit("Not enough data to compute trend.")

    short_ma = moving_average(closes, short_window)
    long_ma = moving_average(closes, long_window)

    short_latest = short_ma[-1]
    long_latest = long_ma[-1]

    recent_change = closes[-1] - closes[-2]
    slope_note = "上涨" if recent_change > 0 else "下跌" if recent_change < 0 else "持平"

    if short_latest > long_latest and recent_change > 0:
        decision = "买入"
    elif short_latest < long_latest and recent_change < 0:
        decision = "卖出"
    else:
        decision = "观望"

    summary = (
        f"最新收盘价: {closes[-1]:.2f} (USD/oz)\n"
        f"短期均线({short_window}日): {short_latest:.2f}\n"
        f"长期均线({long_window}日): {long_latest:.2f}\n"
        f"最近走势: {slope_note}\n"
        f"建议: {decision}"
    )

    return decision, summary


def main() -> int:
    points = fetch_prices()
    decision, summary = analyze(points)

    print("黄金价格走势分析")
    print("-" * 40)
    print(summary)
    print("\n免责声明: 本程序仅供学习参考，不构成投资建议。")

    return 0


if __name__ == "__main__":
    sys.exit(main())
