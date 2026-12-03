import unittest

from helloworld import main
from wheezy.http.functional import WSGIClient


class HelloworldTestCase(unittest.TestCase):
    def setUp(self):
        self.client = WSGIClient(main)

    def tearDown(self):
        del self.client
        self.client = None

    def test_welcome(self):
        """Ensure welcome page is rendered."""
        assert self.client.get("/") == 200
        assert "Hello" in self.client.content

    def test_welcome2(self):
        """Ensure welcome2 page is rendered."""
        assert self.client.get("/welcome2") == 200
        assert "Hello" in self.client.content

    def test_now(self):
        """Ensure now page is rendered."""
        assert self.client.get("/now") == 200
        assert "It is" in self.client.content

    def test_now2(self):
        """Ensure welcome page is rendered."""
        assert self.client.get("/now2") == 200
        assert "It is" in self.client.content
