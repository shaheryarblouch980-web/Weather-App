import json
import urllib.error
import urllib.parse
import urllib.request

from flask import Flask, render_template_string, request

app = Flask(__name__)


def theme_for(description):
    """Pick two background colours and an icon to match the weather."""
    d = description.lower()
    if "thunder" in d:
        return "#232046", "#6b4fa0", "⛈️"
    if any(w in d for w in ("rain", "drizzle", "shower")):
        return "#0f3057", "#3b7ea1", "🌧️"
    if any(w in d for w in ("snow", "sleet", "blizzard", "ice")):
        return "#4a6d8c", "#a9c6d9", "❄️"
    if any(w in d for w in ("fog", "mist", "haze", "smoke")):
        return "#4b5563", "#9ca3af", "🌫️"
    if any(w in d for w in ("cloud", "overcast")):
        return "#33507a", "#8fa8c8", "☁️"
    return "#1d4ed8", "#f59e0b", "☀️"


def get_weather(city):
    url = f"https://wttr.in/{urllib.parse.quote(city, safe='')}?format=j1"
    with urllib.request.urlopen(url, timeout=15) as reply:
        data = json.load(reply)
    now = data["current_condition"][0]
    area = data["nearest_area"][0]
    days = [
        {"date": d["date"], "high": d["maxtempC"], "low": d["mintempC"]}
        for d in data["weather"][:3]
    ]
    return {
        "place": area["areaName"][0]["value"],
        "country": area["country"][0]["value"],
        "temp": now["temp_C"],
        "feels": now["FeelsLikeC"],
        "desc": now["weatherDesc"][0]["value"].strip(),
        "humidity": now["humidity"],
        "wind": now["windspeedKmph"],
        "days": days,
    }


PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Weather App</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; padding: 24px; color: #fff;
         font-family: "Trebuchet MS", sans-serif;
         background: linear-gradient(160deg, {{ top }}, {{ bottom }}) fixed; }
  main { max-width: 520px; margin: auto; text-align: center; }
  form { display: flex; gap: 8px; }
  input { flex: 1; min-width: 0; padding: 14px 18px; border: 0; border-radius: 30px; font-size: 16px; }
  button { padding: 14px 22px; border: 0; border-radius: 30px; background: #ffd166;
           color: #1f2937; font-weight: bold; cursor: pointer; }
  .icon { font-size: 80px; margin-top: 24px; }
  .temp { font-size: 96px; font-weight: bold; line-height: 1; }
  .panel { background: rgba(0,0,0,.28); border-radius: 18px; padding: 16px; margin-top: 16px; }
  .row { display: flex; justify-content: space-between; gap: 8px; }
  .row div { flex: 1; }
  footer { margin-top: 32px; font-size: 14px; }
</style>
</head>
<body>
<main>
  <h1>Weather App</h1>
  <form>
    <input name="city" value="{{ city }}" placeholder="City name, e.g. Lahore" required>
    <button>Show weather</button>
  </form>

  {% if error %}<p class="panel">{{ error }}</p>{% endif %}

  {% if w %}
    <div class="icon">{{ icon }}</div>
    <div class="temp">{{ w.temp }}°C</div>
    <h2>{{ w.place }}, {{ w.country }}</h2>
    <p>{{ w.desc }}</p>
    <div class="panel row">
      <div>Feels like<br><b>{{ w.feels }}°C</b></div>
      <div>Humidity<br><b>{{ w.humidity }}%</b></div>
      <div>Wind<br><b>{{ w.wind }} km/h</b></div>
    </div>
    <div class="panel row">
      {% for d in w.days %}
      <div>{{ d.date }}<br><b>{{ d.high }}° / {{ d.low }}°</b></div>
      {% endfor %}
    </div>
  {% endif %}

  <footer>M.Shaheryar, Creator of App</footer>
</main>
</body>
</html>
"""


@app.route("/")
def home():
    city = request.args.get("city", "").strip()
    w, error = None, None
    top, bottom, icon = "#312e81", "#f97316", "🌤️"  # start screen: sunset
    if city:
        try:
            w = get_weather(city)
            top, bottom, icon = theme_for(w["desc"])
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError):
            error = "Could not get the weather. Check the city name and your internet, then try again."
    return render_template_string(PAGE, city=city, w=w, error=error,
                                  top=top, bottom=bottom, icon=icon)


if __name__ == "__main__":
    app.run(debug=True)