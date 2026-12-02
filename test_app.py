import unittest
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

    def test_category_change(self):
        preferences, matches = app.filter_catalogue("Find headphones below 5000", "unit-change")
        self.assertEqual(preferences["category"], "headphones")
        self.assertTrue(all(product["category"] == "headphones" for product in matches))

    def test_no_match_returns_empty(self):
        preferences, matches = app.filter_catalogue("Find Apple laptops below 10000", "unit-none")
        self.assertEqual(matches, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
