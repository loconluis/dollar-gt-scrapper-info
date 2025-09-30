from fastapi import FastAPI
from bs4 import BeautifulSoup, Tag
from bs4._typing import _AtMostOneTag
import requests
import json
import constants


def get_data() -> list[dict[str, str | float | bool]]:
    response = requests.get(constants.INFO_DOLAR_URI, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    table = soup.find("table", id="Dolar")
    if not table:
        raise ValueError("Table with id 'Dolar' not found")

    data_rows = table.find_all("tr")[1:]
    quotes: list[dict[str, str | float | bool]] = []

    for row in data_rows:
        if not isinstance(row, Tag):
            continue

        cells = row.find_all("td")
        if len(cells) < 6:
            continue

        name_span = cells[0].find("span", class_="nombre")
        if not name_span:
            continue

        name = name_span.text.strip()
        online_span = cells[0].find("span", class_="cambio-online")
        is_online = bool(online_span and online_span.text.strip())

        buy = str(cells[1].get("data-order"))
        sell = str(cells[2].get("data-order"))
        variation_span = str(
            cells[3].find("span", class_="variacion").text.replace("=", "")
        )

        if not all([buy, sell, variation_span]):
            continue

        variation = variation_span

        quote: dict[str, str | float | bool] = {
            "name": name,
            "buy": float(buy),
            "sell": float(sell),
            "variation": variation,
            "is_online": is_online,
        }
        quotes.append(quote)

    return quotes


app = FastAPI()


@app.get("/data-bank")
async def data_bank():
    data = get_data()
    return {"message": "Data bank endpoint", "data": data}


# For Vercel deployment, we need to expose the app
app = app

# Local development
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
