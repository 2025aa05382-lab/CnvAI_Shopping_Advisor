import argparse
import json
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "shopping.db"
CATALOG_PATH = BASE_DIR / "catalogue.json"


def init_database():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS preferences (
            session_id TEXT PRIMARY KEY,
            category TEXT,
            max_price REAL,
            brand TEXT,
            min_rating REAL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()


def load_catalogue():
    with CATALOG_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_preference(session_id, updates):
    conn = sqlite3.connect(DB_PATH)
    current = conn.execute("SELECT * FROM preferences WHERE session_id = ?", (session_id,)).fetchone()
    if current:
        fields = dict(zip([column[1] for column in conn.execute("PRAGMA table_info(preferences)")], current))
        for key, value in updates.items():
            fields[key] = value
    else:
        fields = {"session_id": session_id, "category": None, "max_price": None,
                  "brand": None, "min_rating": None}
        fields.update(updates)
    conn.execute("""
        INSERT INTO preferences(session_id, category, max_price, brand, min_rating)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(session_id) DO UPDATE SET
            category=excluded.category,
            max_price=excluded.max_price,
            brand=excluded.brand,
            min_rating=excluded.min_rating,
            updated_at=CURRENT_TIMESTAMP
    """, (session_id, fields["category"], fields["max_price"], fields["brand"], fields["min_rating"]))
    conn.commit()
    conn.close()


def get_preferences(session_id):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT category, max_price, brand, min_rating FROM preferences WHERE session_id = ?", (session_id,)).fetchone()
    conn.close()
    if not row:
        return {"category": None, "max_price": None, "brand": None, "min_rating": None}
    return dict(zip(["category", "max_price", "brand", "min_rating"], row))


def record_turn(session_id, role, message):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT INTO conversations(session_id, role, message) VALUES (?, ?, ?)", (session_id, role, message))
    conn.commit()
    conn.close()


def parse_request(text):
    text_lower = text.lower()
    updates = {}
    categories = ["laptop", "headphones", "phone", "tablet", "watch"]
    for category in categories:
        if category in text_lower:
            updates["category"] = category
            break
    import re
    price_match = re.search(r"(?:under|below|less than|budget)\s*(?:rs\.?|inr\s*)?([0-9][0-9,]*)", text_lower)
    if price_match:
        updates["max_price"] = float(price_match.group(1).replace(',', ''))
    brand_match = re.search(r"\b(?:brand\s+)?(sony|apple|samsung|dell|hp|lenovo|nothing|boat|bose)\b", text_lower)
    if brand_match:
        updates["brand"] = brand_match.group(1)
    rating_match = re.search(r"(?:rating|rated).*?(?:at least|above|over)?\s*([1-5](?:\.\d+)?)", text_lower)
    if rating_match:
        updates["min_rating"] = float(rating_match.group(1))
    return updates


def filter_catalogue(text, session_id):
    updates = parse_request(text)
    if updates.get("category"):
        previous = get_preferences(session_id)
        if previous["category"] and previous["category"] != updates["category"]:
            updates["brand"] = None
    save_preference(session_id, updates)
    preferences = get_preferences(session_id)
    products = load_catalogue()
    matches = []
    for product in products:
        if preferences["category"] and product["category"] != preferences["category"]:
            continue
        if preferences["brand"] and product["brand"] != preferences["brand"]:
            continue
        if preferences["max_price"] is not None and product["price"] > preferences["max_price"]:
            continue
        if preferences["min_rating"] is not None and product["rating"] < preferences["min_rating"]:
            continue
        matches.append(product)
    matches.sort(key=lambda item: (item["rating"], -item["price"]), reverse=True)
    return preferences, matches[:5]


def format_response(preferences, matches):
    parts = []
    active = []
    if preferences["category"]:
        active.append("category " + preferences["category"])
    if preferences["brand"]:
        active.append("brand " + preferences["brand"])
    if preferences["max_price"] is not None:
        active.append("budget <= INR " + f'{preferences["max_price"]:,.0f}')
    if preferences["min_rating"] is not None:
        active.append("rating >= " + str(preferences["min_rating"]))
    if active:
        parts.append("Preferences: " + ", ".join(active) + ".")
    if not matches:
        parts.append("No catalogue items match all constraints.")
    else:
        parts.append("Top matches:")
        for index, product in enumerate(matches, 1):
            parts.append(f'{index}. {product["brand"]} {product["name"]} - INR {product["price"]:,}; rating {product["rating"]}; {product["details"]}')
    return "\n".join(parts)


def respond(session_id, text):
    record_turn(session_id, "user", text)
    preferences, matches = filter_catalogue(text, session_id)
    response = format_response(preferences, matches)
    record_turn(session_id, "assistant", response)
    return response


def run_cli():
    print("Conversational Shopping Advisor (P11)")
    print("Type 'exit' to quit. Example: 'Find a laptop under 60000'.")
    session_id = "cli-session"
    while True:
        text = input("You: ").strip()
        if text.lower() in {"exit", "quit"}:
            break
        if text:
            print("Assistant:")
            print(respond(session_id, text))


def self_test():
    session_id = "test-session"
    cases = [
        ("Find a laptop under 60000", "budget"),
        ("I prefer Dell", "brand"),
        ("Only options with rating at least 4.5", "rating"),
        ("Show the cheapest that meets my preferences", "constraints"),
        ("Actually, find headphones below 5000", "headphones"),
    ]
    for text, label in cases:
        print(json.dumps({"label": label, "input": text, "response": respond(session_id, text)}, ensure_ascii=False))


if __name__ == "__main__":
    init_database()
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Run deterministic scenario smoke tests")
    args = parser.parse_args()
    if args.test:
        self_test()
    else:
        run_cli()
