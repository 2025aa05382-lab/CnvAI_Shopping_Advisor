import unittest
import io
import json
from contextlib import redirect_stdout
import app


class ShoppingAdvisorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.init_database()

    def test_budget_filter(self):
        preferences, matches = app.filter_catalogue("Find a laptop under 60000", "unit-budget")
        self.assertEqual(preferences["category"], "laptop")
        self.assertLessEqual(preferences["max_price"], 60000)
        self.assertTrue(all(product["price"] <= 60000 for product in matches))

    def test_brand_filter(self):
        preferences, matches = app.filter_catalogue("I prefer Dell", "unit-brand")
        self.assertEqual(preferences["brand"], "dell")
        self.assertTrue(all(product["brand"] == "dell" for product in matches))

    def test_reset_clears_multi_brand_and_ranking(self):
        app.respond("unit-r2-reset", "Find the cheapest Samsung and Apple watches")
        app.save_preference("unit-r2-reset", {
            "category": None,
            "max_price": None,
            "brand": None,
            "brands": None,
            "min_price": None,
            "min_rating": None,
            "ranking_mode": "rating",
        })
        preferences, matches = app.filter_catalogue("Under 60000", "unit-r2-reset")
        self.assertIsNone(preferences["brands"])
        self.assertIsNone(preferences["brand"])
        self.assertEqual(preferences["ranking_mode"], "rating")
        self.assertTrue(all(product["price"] <= 60000 for product in matches))

    def test_cheapest_ranking_survives_lenovo_followup(self):
        app.respond("unit-r3-ranking", "Find the cheapest laptop")
        preferences, matches = app.filter_catalogue("I prefer Lenovo", "unit-r3-ranking")
        self.assertEqual(preferences["ranking_mode"], "cheapest")
        self.assertEqual(preferences["brand"], "lenovo")
        prices = [product["price"] for product in matches]
        self.assertEqual(prices, sorted(prices))
        self.assertEqual(matches[0]["price"], 34965)

    def test_watch_query_clears_stale_samsung_brand(self):
        app.respond("unit-stale-watch-brand", "I prefer Samsung")
        preferences, matches = app.filter_catalogue("Find watches", "unit-stale-watch-brand")
        self.assertEqual(preferences["category"], "watch")
        self.assertIsNone(preferences["brand"])
        self.assertTrue(all(product["category"] == "watch" for product in matches))

    def test_cheapest_samsung_and_apple_watches(self):
        preferences, matches = app.filter_catalogue("Find the cheapest Samsung and Apple watches", "unit-multi-brand-watches")
        self.assertEqual(preferences["category"], "watch")
        self.assertEqual(set(preferences["brands"]), {"samsung", "apple"})
        self.assertTrue(all(product["category"] == "watch" for product in matches))
        self.assertTrue(all(product["brand"] in {"samsung", "apple"} for product in matches))
        prices = [product["price"] for product in matches]
        self.assertEqual(prices, sorted(prices))

    def test_minimum_price_filter(self):
        preferences, matches = app.filter_catalogue("Find a laptop above 30000", "unit-min-price")
        self.assertEqual(preferences["min_price"], 30000)
        self.assertTrue(all(product["category"] == "laptop" for product in matches))
        self.assertTrue(all(product["price"] >= 30000 for product in matches))

    def test_price_above_filter(self):
        preferences, matches = app.filter_catalogue("Find phones above 30000", "unit-phone-above")
        self.assertEqual(preferences["min_price"], 30000)
        self.assertTrue(all(product["category"] == "phone" for product in matches))
        self.assertTrue(all(product["price"] >= 30000 for product in matches))

    def test_price_at_least_filter(self):
        preferences, matches = app.filter_catalogue("Show phones priced at least 30000", "unit-price-at-least")
        self.assertEqual(preferences["min_price"], 30000)

    def test_plural_category_filter(self):
        preferences, matches = app.filter_catalogue("Find the best headphones", "unit-plural-category")
        self.assertEqual(preferences["category"], "headphones")
        self.assertTrue(all(product["category"] == "headphones" for product in matches))

    def test_explicit_rating_sort_mode(self):
        preferences, matches = app.filter_catalogue("Find laptops", "unit-rating-mode", "rating")
        ratings = [product["rating"] for product in matches]
        self.assertEqual(ratings, sorted(ratings, reverse=True))

    def test_rating_at_least_does_not_create_minimum_price(self):
        preferences, matches = app.filter_catalogue("Show rating at least 4.5", "unit-rating-no-price")
        self.assertIsNone(preferences["min_price"])
        self.assertEqual(preferences["min_rating"], 4.5)

    def test_rating_filter(self):
        preferences, matches = app.filter_catalogue("Show rating at least 4.5", "unit-rating")
        self.assertEqual(preferences["min_rating"], 4.5)
        self.assertTrue(all(product["rating"] >= 4.5 for product in matches))

    def test_multi_turn_memory(self):
        app.save_preference("unit-memory", {"category": "laptop", "max_price": 60000})
        preferences, matches = app.filter_catalogue("I prefer Dell", "unit-memory")
        self.assertEqual(preferences["category"], "laptop")
        self.assertEqual(preferences["brand"], "dell")
        self.assertTrue(all(product["category"] == "laptop" for product in matches))

    def test_laptop_to_mobile_switch(self):
        app.respond("unit-laptop-mobile", "Find laptops under 60000")
        preferences, matches = app.filter_catalogue("Find cheapest mobile", "unit-laptop-mobile")
        self.assertEqual(preferences["category"], "phone")
        self.assertIsNone(preferences["max_price"])
        self.assertTrue(all(product["category"] == "phone" for product in matches))

    def test_category_change_clears_old_constraints(self):
        app.respond("unit-category-reset", "Find laptops under 60000")
        app.respond("unit-category-reset", "I prefer Dell")
        app.respond("unit-category-reset", "Only options rated at least 4.5")
        preferences, matches = app.filter_catalogue("Find headphones below 5000", "unit-category-reset")
        self.assertEqual(preferences["category"], "headphones")
        self.assertIsNone(preferences["brand"])
        self.assertIsNone(preferences["min_rating"])
        self.assertEqual(preferences["max_price"], 5000)

    def test_category_change(self):
        preferences, matches = app.filter_catalogue("Find headphones below 5000", "unit-change")
        self.assertEqual(preferences["category"], "headphones")
        self.assertTrue(all(product["category"] == "headphones" for product in matches))

    def test_no_match_returns_empty(self):
        preferences, matches = app.filter_catalogue("Find Apple laptops below 10000", "unit-none")
        self.assertEqual(matches, [])

    def test_explicit_brand_survives_category_switch(self):
        app.respond("unit-brand-switch", "Find a laptop under 60000")
        app.respond("unit-brand-switch", "I prefer Dell")
        response = app.respond("unit-brand-switch", "Find Sony headphones under 5000")
        self.assertIn("brand sony", response)
        self.assertIn("sony WH-CH520", response)
        self.assertNotIn("boAt", response)

    def test_cheapest_request_sorts_by_price(self):
        preferences, matches = app.filter_catalogue("Find the cheapest laptop under 60000", "unit-cheapest")
        prices = [product["price"] for product in matches]
        self.assertEqual(prices, sorted(prices))

    def test_explicit_cheapest_sort_mode(self):
        preferences, matches = app.filter_catalogue("I prefer Dell", "unit-cheapest-mode", "cheapest")
        prices = [product["price"] for product in matches]
        self.assertEqual(prices, sorted(prices))

    def test_catalogue_has_one_thousand_additions(self):
        catalogue = app.load_catalogue()
        self.assertEqual(len(catalogue), 1012)

    def test_invalid_rating_is_rejected(self):
        response = app.respond("unit-invalid-rating", "Find laptops with rating at least 50")
        self.assertIn("rating must be between 1 and 5", response)

    def test_negative_budget_is_rejected(self):
        response = app.respond("unit-negative-budget", "Find headphones under -500")
        self.assertIn("budget cannot be negative", response)

    def test_smoke_run_is_repeatable(self):
        output_runs = []
        for _ in range(2):
            output = io.StringIO()
            with redirect_stdout(output):
                app.self_test()
            output_runs.append(output.getvalue())
        self.assertEqual(output_runs[0], output_runs[1])
        rows = [json.loads(line) for line in output_runs[0].splitlines()]
        self.assertEqual(len(rows), 8)
        self.assertEqual(sum(row["type"] == "functional" for row in rows), 5)
        self.assertEqual(sum(row["type"] == "edge" for row in rows), 3)
        self.assertIn("laptop", rows[3]["actual"])
        self.assertIn("sony WH-CH520", rows[4]["actual"])
        self.assertIn("No catalogue items", rows[5]["actual"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
