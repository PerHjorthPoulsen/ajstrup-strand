#!/usr/bin/env python3
import json
import re
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

LAT, LON = 56.0406, 10.2709

MARINE_URL = (
    "https://marine-api.open-meteo.com/v1/marine"
    f"?latitude={LAT}&longitude={LON}&current=sea_surface_temperature&timezone=Europe%2FCopenhagen"
)
FORECAST_URL = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}&current=temperature_2m,wind_speed_10m,wind_direction_10m"
    "&wind_speed_unit=ms&timezone=Europe%2FCopenhagen"
)

MONTHS = [
    "jan.", "feb.", "mar.", "apr.", "maj", "jun.",
    "jul.", "aug.", "sep.", "okt.", "nov.", "dec.",
]

COMPASS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def fetch(url):
    with urllib.request.urlopen(url, timeout=20) as resp:
        return json.load(resp)


def fmt_1dec(value):
    return f"{value:.1f}".replace(".", ",")


def degrees_to_compass(deg):
    idx = round(deg / 45) % 8
    return COMPASS[idx]


def main():
    marine = fetch(MARINE_URL)
    forecast = fetch(FORECAST_URL)

    water_temp = marine["current"]["sea_surface_temperature"]
    air_temp = forecast["current"]["temperature_2m"]
    wind_speed = forecast["current"]["wind_speed_10m"]
    wind_dir_deg = forecast["current"]["wind_direction_10m"]

    tag = round(water_temp)
    water_str = fmt_1dec(water_temp) + "°"
    air_str = fmt_1dec(air_temp) + "°"
    wind_speed_str = f"{round(wind_speed)} m/s"
    wind_dir_str = degrees_to_compass(wind_dir_deg)

    now = datetime.now(ZoneInfo("Europe/Copenhagen"))
    updated_str = f"Opdateret {now.day}. {MONTHS[now.month - 1]} kl. {now.strftime('%H:%M')}"

    path = "index.html"
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    def replace_span(html, elem_id, new_text):
        pattern = rf'(id="{elem_id}"[^>]*>)(.*?)(</span>)'
        return re.sub(pattern, lambda m: m.group(1) + new_text + m.group(3), html, count=1)

    def replace_p(html, elem_id, new_text):
        pattern = rf'(id="{elem_id}"[^>]*>)(.*?)(</p>)'
        return re.sub(pattern, lambda m: m.group(1) + new_text + m.group(3), html, count=1)

    html = replace_p(html, "headline", f"Svøm {tag} tag")
    html = replace_span(html, "vand", water_str)
    html = replace_span(html, "luft", air_str)
    html = replace_span(html, "vindretning", wind_dir_str)
    html = replace_span(html, "vindhastighed", wind_speed_str)
    html = replace_span(html, "opdateret", updated_str)

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Updated: water={water_str} air={air_str} wind={wind_dir_str} {wind_speed_str} at {updated_str}")


if __name__ == "__main__":
    main()
