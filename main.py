import unittest
from unittest.mock import patch, MagicMock
import requests
import io
from crawler import WebCrawler


class WebCrawlerTests(unittest.TestCase):
    @patch('requests.get')
    def test_crawl_success(self, mock_get):
        sample_html = """
        <html><body>
            <h1>Welcome!</h1>
            <a href="/about">About Us</a>
        </body></html>
        """
        mock_response = MagicMock()
        mock_response.text = sample_html
        mock_get.return_value = mock_response

        crawler = WebCrawler()
        crawler.crawl("https://example.com")

        # Verify content indexed
        self.assertIn("https://example.com", crawler.index)
        # Verify internal link visited
        self.assertIn("https://example.com/about", crawler.visited)

    @patch('requests.get')
    def test_crawl_error(self, mock_get):
        mock_get.side_effect = requests.exceptions.RequestException("Test Error")

        crawler = WebCrawler()
        with patch('sys.stdout', new_callable=io.StringIO) as fake_out:
            crawler.crawl("https://example.com")
            self.assertIn("Error crawling https://example.com: Test Error",
                          fake_out.getvalue())

    def test_search_case_insensitive(self):
        crawler = WebCrawler()
        crawler.index["page1"] = "This has the Keyword inside"
        results = crawler.search("keyword")
        self.assertEqual(results, ["page1"])  # case-insensitive match

    def test_search_no_results(self):
        crawler = WebCrawler()
        crawler.index["page1"] = "Nothing useful here"
        results = crawler.search("missing")
        self.assertEqual(results, [])

    def test_already_visited(self):
        crawler = WebCrawler()
        crawler.visited.add("https://example.com")
        crawler.crawl("https://example.com")  # should not recurse
        self.assertEqual(len(crawler.visited), 1)

    def test_print_results(self):
        crawler = WebCrawler()
        with patch('sys.stdout', new_callable=io.StringIO) as fake_out:
            crawler.print_results(["https://test.com/result"])
            output = fake_out.getvalue()
            self.assertIn("Search results:", output)
            self.assertIn("https://test.com/result", output)

    def test_print_no_results(self):
        crawler = WebCrawler()
        with patch('sys.stdout', new_callable=io.StringIO) as fake_out:
            crawler.print_results([])
            self.assertIn("No results found.", fake_out.getvalue())


if __name__ == "__main__":
    unittest.main()
