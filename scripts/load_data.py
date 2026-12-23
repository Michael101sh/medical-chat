"""Load data/articles.csv into MongoDB. Runs once from docker compose.

Every field is stored as it is in the CSV, as a string. The only change is `year`,
which is stored as a number. No indexes are created.
"""

import csv
import os
import sys

from pymongo import MongoClient

CSV_PATH = "/data/articles.csv"
BATCH = 1000


def main() -> None:
    client = MongoClient(os.environ["MONGO_URI"])
    articles = client[os.environ["MONGO_DB"]]["articles"]

    existing = articles.estimated_document_count()
    if existing:
        print(f"articles already has {existing} papers, nothing to load")
        return

    csv.field_size_limit(sys.maxsize)
    loaded = 0
    with open(CSV_PATH, newline="", encoding="utf-8") as handle:
        batch = []
        for row in csv.DictReader(handle):
            row["year"] = int(row["year"]) if row["year"] else None
            batch.append(row)
            if len(batch) == BATCH:
                articles.insert_many(batch)
                loaded += len(batch)
                batch = []
        if batch:
            articles.insert_many(batch)
            loaded += len(batch)
    print(f"loaded {loaded} papers into {articles.full_name}")


if __name__ == "__main__":
    main()
