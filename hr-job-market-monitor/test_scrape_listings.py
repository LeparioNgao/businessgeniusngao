import unittest

from scrape_listings import parse_listing_cards


class ParseListingCardsTests(unittest.TestCase):
    def test_extracts_four_fields(self):
        html = """
        <div class="quote">
          <span class="text">“Build useful products.”</span>
          <span class="small-author">Wrong class</span>
          <small class="author">Ada Example</small>
          <a href="/author/ada-example">Biography</a>
          <div class="tags"><a class="tag">python</a><a class="tag">jobs</a></div>
        </div>
        """
        result = parse_listing_cards(html, "https://quotes.toscrape.com")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["author"], "Ada Example")
        self.assertEqual(result[0]["tags"], "python|jobs")
        self.assertEqual(result[0]["author_url"], "https://quotes.toscrape.com/author/ada-example")

    def test_skips_card_missing_required_fields(self):
        html = '<div class="quote"><small class="author">Ada</small></div>'
        self.assertEqual(parse_listing_cards(html, "https://quotes.toscrape.com"), [])


if __name__ == "__main__":
    unittest.main()
