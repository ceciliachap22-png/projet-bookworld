import pandas as pd
import sqlite3
import requests
from bs4 import BeautifulSoup


# Extraction CSV
def extract_csv():

    sales = pd.read_csv("sales_raw.csv")

    sales = sales.drop(
        columns=[
            "customer_first_name",
            "customer_last_name"
        ]
    )

    sales["order_date"] = pd.to_datetime(
        sales["order_date"]
    )

    return sales


# Extraction SQLite
def extract_sqlite():

    conn = sqlite3.connect(
        "bookworld_reference.db"
    )

    countries = pd.read_sql(
        "SELECT * FROM countries",
        conn
    )

    conn.close()

    return countries


# Scraping
def scrape_books():

    url = "https://books.toscrape.com/"

    # Un timeout est ajouté afin d'éviter qu'une attente
    # trop longue bloque l'exécution du pipeline.
    #
    # Un bloc try/except permet de gérer les erreurs
    # réseau éventuelles et d'éviter l'arrêt brutal du script.

    try:

        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()

    except Exception as e:

        print(
            "Erreur lors du scraping :",
            e
        )

        return pd.DataFrame(
            columns=[
                "book_name",
                "price_gbp"
            ]
        )

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    livres = soup.find_all(
        "article",
        class_="product_pod"
    )

    

    titles = []
    prices = []

    for livre in livres:

        titles.append(
            livre.h3.a["title"]
        )

        price = (
            livre.find(
                "p",
                class_="price_color"
            )
            .text
            .replace("Â", "")
            .replace("£", "")
        )

        prices.append(price)

    books_df = pd.DataFrame({
        "book_name": titles,
        "price_gbp": prices
    })

    books_df["price_gbp"] = (
        books_df["price_gbp"]
        .astype(float)
    )

    return books_df


# API Frankfurter
def get_exchange_rate():

    url = (
        "https://api.frankfurter.app/latest"
        "?from=GBP&to=EUR"
    )

    # Un try/except est utilisé afin de gérer les
    # éventuelles indisponibilités de l'API.
    #
    # En cas d'erreur, le pipeline continue avec
    # une valeur par défaut de 1 afin d'éviter
    # un arrêt complet du traitement.

    try:

        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        return data["rates"]["EUR"]

    except Exception as e:

        print(
            "Erreur API Frankfurter :",
            e
        )

        return 1


# Transformation
def transform_data(
    sales,
    countries,
    books_df,
    exchange_rate
):

    sales_enriched = sales.merge(
        books_df,
        on="book_name",
        how="left"
    )

    sales_enriched["revenue_gbp"] = (
        sales_enriched["quantity"]
        * sales_enriched["price_gbp"]
        * (
            1 -
            sales_enriched["discount_rate"]
        )
    )

    sales_enriched["revenue_eur"] = (
        sales_enriched["revenue_gbp"]
        * exchange_rate
    )

    sales_by_country = (
        sales_enriched
        .groupby("country_code")
        .agg(
            total_orders=(
                "order_id",
                "nunique"
            ),
            total_quantity=(
                "quantity",
                "sum"
            ),
            total_revenue_gbp=(
                "revenue_gbp",
                "sum"
            ),
            total_revenue_eur=(
                "revenue_eur",
                "sum"
            )
        )
        .reset_index()
    )

    sales_by_country = (
        sales_by_country.merge(
            countries[
                [
                    "country_code",
                    "country_name"
                ]
            ],
            on="country_code",
            how="left"
        )
    )

    sales_by_country["country_name"] = (
        sales_by_country["country_name"]
        .fillna("Unknown")
    )

    return sales_by_country


# Chargement final
def load_final_database(
    sales_by_country
):

    conn = sqlite3.connect(
        "bookworld_final.db"
    )

    with open(
        "schema_final.sql",
        "r"
    ) as file:

        schema = file.read()

    conn.executescript(schema)

    sales_by_country.to_sql(
        "sales_by_country",
        conn,
        if_exists="append",
        index=False
    )

    conn.close()


# Main
def main():

    sales = extract_csv()

    countries = extract_sqlite()

    books_df = scrape_books()

    exchange_rate = get_exchange_rate()

    sales_by_country = transform_data(
        sales,
        countries,
        books_df,
        exchange_rate
    )

    load_final_database(
        sales_by_country
    )

    print("Base finale créée avec succès.")
    print("Pipeline BookWorld exécuté")


if __name__ == "__main__":
    main()