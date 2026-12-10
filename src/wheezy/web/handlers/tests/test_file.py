import os.path
import unittest
from unittest.mock import Mock

from wheezy.web.handlers.file import FileHandler, file_handler
from wheezy.web.handlers.method import handler_factory

rootdir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class FileHandlerTestCase(unittest.TestCase):
    """Test the ``FileHandler``."""

    def setUp(self):
        self.options = {}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.route_args = {}
        self.mock_request.environ = {"route_args": self.route_args}
        self.mock_request.root_path = "my_site/"
        self.handler = handler_factory(
            FileHandler, self.mock_request, root=rootdir
        )

    def test_get_out_of_root_path(self):
        """if requested file is not within root directory
        respond with HTTP forbidden.
        """
        self.route_args["path"] = "../forbidden.txt"
        response = self.handler.get()
        assert response.status_code == 403

    def test_get_sibling_with_root_prefix(self):
        """A sibling path sharing the root name as prefix is forbidden."""
        handler = handler_factory(
            FileHandler,
            self.mock_request,
            root=os.path.join(rootdir, "static"),
        )
        self.route_args["path"] = "../static-secret/x.txt"
        assert handler.get().status_code == 403

    def test_get_absolute_path_outside_root(self):
        """An absolute path outside the root is forbidden."""
        self.route_args["path"] = os.path.abspath(
            os.path.join(rootdir, "..", "__init__.py")
        )
        assert self.handler.get().status_code == 403

    def test_get_not_found(self):
        """Requested file not found, respond with HTTP not found."""
        self.route_args["path"] = "not_found.txt"
        response = self.handler.get()
        assert response.status_code == 404

    def test_get_not_a_file(self):
        """Requested path is valid but it is not a file."""
        self.route_args["path"] = "tests"
        response = self.handler.get()
        assert response.status_code == 403

    def test_get_file(self):
        """Requested path is valid."""
        self.route_args["path"] = "tests/test_file.py"
        response = self.handler.get()
        assert response.status_code == 200
        assert response.content_type == "text/x-python"
        assert response.encoding is None

    def test_head(self):
        """Requested with HTTP HEAD method."""
        self.route_args["path"] = "tests/test_file.py"
        response = self.handler.head()
        assert response.status_code == 200
        assert not response.buffer


class FileHandlerFactoryTestCase(unittest.TestCase):
    """Test the ``file_handler``."""

    def setUp(self):
        self.options = {}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.route_args = {}
        self.mock_request.method = "GET"
        self.mock_request.environ = {"route_args": self.route_args}
        self.mock_request.root_path = "my_site/"

    def test_get(self):
        """get."""
        self.route_args["path"] = "tests/test_file.py"
        response = file_handler(rootdir)(self.mock_request)
        assert response.status_code == 200
