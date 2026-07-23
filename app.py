import requests
from bs4 import BeautifulSoup
from flask import Flask, render_template_string, redirect, url_for

app = Flask(__name__)

URL = "https://www.galwaygaa.ie/fixtures/?user=44"


def get_fixtures():

    response = requests.get(
        URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    fixtures = []

    fixture_rows = soup.select("ul.fixtures")

    for row in fixture_rows:

        home_team = row.get("data-hometeam", "").strip()
        away_team = row.get("data-awayteam", "").strip()

        if (
            "Rahoon-Newcastle" not in home_team
            and "Rahoon-Newcastle" not in away_team
        ):
            continue

        date = row.get("data-date", "").strip()
        time = row.get("data-time", "").strip()
        venue = row.get("data-venue", "").strip()
        competition = row.get("data-compname", "").strip()

        if not date or date.lower() in ["unknown", "date unknown"]:
            continue

        if home_team == "Rahoon-Newcastle":
            match = f"Rahoon-Newcastle v {away_team}"
        else:
            match = f"{home_team} v Rahoon-Newcastle"

        fixture = {
            "date": date,
            "time": time if time else "TBC",
            "competition": competition if competition else "Unknown",
            "match": match,
            "venue": venue if venue else "TBC"
        }

        if fixture not in fixtures:
            fixtures.append(fixture)

    return fixtures


HTML = """
<!DOCTYPE html>
<html>

<head>

<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Rahoon-Newcastle Fixtures</title>

<style>

body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 15px;
    background: #f2f2f2;
}

.container {
    max-width: 700px;
    margin: auto;
}

h1 {
    text-align: center;
    font-size: 26px;
}

.refresh {
    display: block;
    text-align: center;
    padding: 14px;
    background: #333;
    color: white;
    text-decoration: none;
    border-radius: 8px;
    margin-bottom: 15px;
}

.status {
    text-align: center;
    margin-bottom: 15px;
    color: #555;
}

.fixture {
    background: white;
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 12px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.15);
}

.date {
    font-size: 20px;
    font-weight: bold;
}

.match {
    font-size: 19px;
    margin-top: 8px;
}

.details {
    margin-top: 10px;
    color: #555;
    line-height: 1.7;
}

</style>

</head>

<body>

<div class="container">

<h1>
Rahoon-Newcastle<br>
Hurling Fixtures
</h1>

<a class="refresh" href="/refresh">
🔄 Refresh Fixtures
</a>

<div class="status">
{{ fixtures|length }} fixtures found
</div>

{% for fixture in fixtures %}

<div class="fixture">

<div class="date">
{{ fixture.date }}
</div>

<div class="match">
{{ fixture.match }}
</div>

<div class="details">

🕒 {{ fixture.time }}<br>

🏆 {{ fixture.competition }}<br>

📍 {{ fixture.venue }}

</div>

</div>

{% else %}

<div class="fixture">
No fixtures found.
</div>

{% endfor %}

</div>

</body>

</html>
"""


@app.route("/")
def home():

    fixtures = get_fixtures()

    return render_template_string(
        HTML,
        fixtures=fixtures
    )


@app.route("/refresh")
def refresh():

    return redirect(url_for("home"))


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000
    )