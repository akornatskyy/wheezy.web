import unittest

from hello import main
from wheezy.http.functional import WSGIClient


class HelloTestCase(unittest.TestCase):
    def setUp(self):
        self.client = WSGIClient(main)

    def tearDown(self):
        del self.client
        self.client = None

    def test_home(self):
        """Ensure welcome page is rendered."""
        assert self.client.get("/") == 200
        assert self.client.content == "Hello World!"

    def test_welcome(self):
        """Ensure welcome page is rendered."""
        assert self.client.get("/welcome") == 200
        assert self.client.content == "Hello World!"
