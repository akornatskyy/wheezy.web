import unittest
from unittest.mock import Mock, patch

from wheezy.core.i18n import null_translations
from wheezy.core.url import urlparts

from wheezy.web.handlers import base
from wheezy.web.handlers.base import (
    BaseHandler,
    RedirectRouteHandler,
    permanent_redirect_handler,
    redirect_handler,
)
from wheezy.web.handlers.method import handler_factory


class BaseHandlerTestCase(unittest.TestCase):
    """Test the ``BaseHandler``."""

    def setUp(self):
        self.options = {
            "AUTH_COOKIE": "_a",
            "AUTH_COOKIE_PATH": "members",
            "AUTH_COOKIE_DOMAIN": "python.org",
            "AUTH_COOKIE_SECURE": True,
            "HTTP_COOKIE_SAMESITE": None,
            "HTTP_COOKIE_SECURE": False,
            "HTTP_COOKIE_HTTPONLY": False,
            "translations_manager": {"en": "translations"},
        }
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {"locale": "en"}}
        self.mock_request.method = "GET"
        self.mock_request.root_path = "my_site/"
        self.mock_request.cookies = {}
        self.mock_request.urlparts = urlparts(
            scheme="https", netloc="python.org"
        )
        self.handler = handler_factory(BaseHandler, self.mock_request)
        assert isinstance(self.handler, BaseHandler)

    def test_context(self):
        """context"""
        context = self.handler.context
        assert tuple(sorted(context.keys())) == (
            "errors",
            "locale",
            "principal",
        )


class BaseHandlerRoutingTestCase(unittest.TestCase):
    """Test the ``BaseHandler`` routing."""

    def setUp(self):
        self.options = {}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {}}
        self.mock_request.method = "GET"
        self.mock_request.root_path = "my_site/"
        self.mock_request.urlparts = urlparts(
            scheme="https", netloc="python.org"
        )
        self.handler = handler_factory(BaseHandler, self.mock_request)
        assert isinstance(self.handler, BaseHandler)

    def test_path_for(self):
        """path_for."""
        mock_path_for = Mock(return_value="welcome")
        self.options["path_for"] = mock_path_for

        assert self.handler.path_for("default") == "my_site/welcome"
        mock_path_for.assert_called_once_with("default")

    def test_absolute_url_for(self):
        """absolute_url_for."""
        mock_path_for = Mock(return_value="welcome")
        self.options["path_for"] = mock_path_for

        url = self.handler.absolute_url_for("default")
        assert url == "https://python.org/my_site/welcome"
        mock_path_for.assert_called_once_with("default")

    def test_redirect_and_see_other(self):
        """redirect_for and see_other: non-ajax request."""
        mock_path_for = Mock(return_value="welcome")
        self.options["path_for"] = mock_path_for
        self.mock_request.ajax = False

        response = self.handler.redirect_for("default")
        assert response.status_code == 302
        url = response.headers[-1][1]
        assert url == "https://python.org/my_site/welcome"

        response = self.handler.see_other_for("default")
        assert response.status_code == 303
        url = response.headers[-1][1]
        assert url == "https://python.org/my_site/welcome"

    def test_ajax_redirect_see_other(self):
        """redirect_for and see_other_fori: ajax request."""
        mock_path_for = Mock(return_value="welcome")
        self.options["path_for"] = mock_path_for
        self.mock_request.ajax = True

        response = self.handler.redirect_for("default")
        assert response.status_code == 207
        url = response.headers[-1][1]
        assert url == "https://python.org/my_site/welcome"

        response = self.handler.see_other_for("default")
        assert response.status_code == 207
        url = response.headers[-1][1]
        assert url == "https://python.org/my_site/welcome"


class BaseHandlerI18NTestCase(unittest.TestCase):
    """Test the ``BaseHandler`` i18n."""

    def setUp(self):
        self.options = {}
        mock_request = Mock()
        mock_request.options = self.options
        mock_request.environ = {"route_args": {}}
        self.handler = handler_factory(BaseHandler, mock_request)
        assert isinstance(self.handler, BaseHandler)

    def test_locale(self):
        """Ensure default implemenation takes locale from route_args."""
        self.handler.route_args["locale"] = "en"
        assert self.handler.locale == "en"

    def test_no_locale(self):
        """Ensure default implemenation takes locale from route_args."""
        assert self.handler.locale == ""

    def test_translations(self):
        """Translations returned per current locale."""
        translations_manager = {"en": "en-trans", "uk": "uk-trans"}
        self.handler.route_args["locale"] = "uk"
        self.options["translations_manager"] = translations_manager
        assert self.handler.translations == "uk-trans"

    def test_translation(self):
        """By default null_translation returned. Classes drived
        from BaseHandler must override this property.
        """
        assert null_translations == self.handler.translation

    def test_gettext(self):
        """gettext."""
        assert self.handler.gettext("x") == "x"

    def test_gettext2(self):
        """_."""
        assert self.handler._("x") == "x"


class BaseHandlerModelsTestCase(unittest.TestCase):
    """Test the ``BaseHandler`` models."""

    def setUp(self):
        self.options = {}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {}}
        self.handler = handler_factory(BaseHandler, self.mock_request)
        assert isinstance(self.handler, BaseHandler)

    def test_errors(self):
        """errors is an empty dict."""
        assert self.handler.errors == {}

    def test_try_update_model(self):
        """try_update_model"""
        translations_manager = {"en": {"validation": null_translations}}
        self.handler.route_args["locale"] = "en"
        self.options["translations_manager"] = translations_manager
        self.mock_request.form = {"name": ["test"]}
        model = {"name": ""}
        assert self.handler.try_update_model(model)
        assert model["name"] == "test"


class BaseHandlerTemplatesTestCase(unittest.TestCase):
    """Test the ``BaseHandler`` templates."""

    def setUp(self):
        self.options = {"AUTH_COOKIE": "_a"}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {"locale": "en"}}
        self.mock_request.root_path = "my_site/"
        self.mock_request.cookies = {}
        self.handler = handler_factory(BaseHandler, self.mock_request)
        assert isinstance(self.handler, BaseHandler)

    def test_helpers(self):
        """template helpers."""
        assert tuple(sorted(self.handler.helpers.keys())) == (
            "_",
            "absolute_url_for",
            "errors",
            "locale",
            "path_for",
            "principal",
            "resubmission",
            "route_args",
            "xsrf",
        )

    def test_render_template(self):
        """render_template."""
        mock_render_template = Mock(return_value="html")
        self.options["render_template"] = mock_render_template
        assert self.handler.render_template("signin.html") == "html"
        assert mock_render_template.called

    def test_render_template_with_kwargs(self):
        """render_template with optional data arguments."""

        def render_template(template_name, data):
            assert template_name == "signin.html"
            assert data["test"] == 10
            return "html"

        self.options["render_template"] = render_template
        assert self.handler.render_template("signin.html", test=10) == "html"

    def test_render_response(self):
        """render_response."""
        mock_render_template = Mock(return_value="html")
        self.options.update(
            {
                "render_template": mock_render_template,
                "CONTENT_TYPE": "text/plain",
                "ENCODING": "UTF-8",
            }
        )
        response = self.handler.render_response("signin.html")
        assert mock_render_template.called
        assert response.status_code == 200
        assert response.content_type == "text/plain"

    def test_json_response(self):
        """json_response."""
        self.options.update({"ENCODING": "UTF-8"})
        patcher = patch.object(base, "json_response")
        mock_json_response = patcher.start()
        mock_json_response.return_value = "response"

        assert self.handler.json_response({}) == "response"

        patcher.stop()
        mock_json_response.assert_called_once_with({}, "UTF-8")


class BaseHandlerAuthenticationTestCase(unittest.TestCase):
    """Test the ``BaseHandler`` authentication."""

    def setUp(self):
        self.options = {
            "AUTH_COOKIE": "_a",
            "AUTH_COOKIE_PATH": "members",
            "AUTH_COOKIE_DOMAIN": "python.org",
            "AUTH_COOKIE_SECURE": True,
            "HTTP_COOKIE_SAMESITE": None,
            "HTTP_COOKIE_SECURE": False,
            "HTTP_COOKIE_HTTPONLY": False,
        }
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {}}
        self.mock_request.root_path = "my_site/"
        self.mock_request.cookies = {}
        self.handler = handler_factory(BaseHandler, self.mock_request)
        assert isinstance(self.handler, BaseHandler)

    def test_getprincipal_auth_cookie_not_available(self):
        """auth cookie has not been supplied in request."""
        assert self.handler.getprincipal() is None

    def test_getprincipal_auth_cookie_expired(self):
        """auth cookie has been expired."""
        self.mock_request.cookies["_a"] = "x"
        mock_ticket = Mock()
        mock_ticket.decode.return_value = (None, None)
        self.options["ticket"] = mock_ticket

        assert self.handler.getprincipal() is None
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_a"
        assert cookie.path == "my_site/members"
        assert cookie.domain == "python.org"

    def test_getprincipal_renew_ticket(self):
        """ticket decoded but needs renewal."""
        self.mock_request.cookies["_a"] = "x"
        mock_ticket = Mock()
        mock_ticket.max_age = 100
        mock_ticket.decode.return_value = ("15747\x1f\x1f\x1f", 40)
        mock_ticket.encode.return_value = "encrypted"
        self.options["ticket"] = mock_ticket

        principal = self.handler.getprincipal()
        assert principal.id == "15747"
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_a"
        assert cookie.value == "encrypted"
        assert cookie.path == "my_site/members"
        assert cookie.domain == "python.org"

    def test_getprincipal_valid_ticket(self):
        """ticket decoded."""
        self.mock_request.cookies["_a"] = "x"
        mock_ticket = Mock()
        mock_ticket.max_age = 100
        mock_ticket.decode.return_value = ("15747\x1f\x1f\x1f", 80)
        self.options["ticket"] = mock_ticket

        principal = self.handler.getprincipal()
        assert principal.id == "15747"
        assert not self.handler.cookies
        assert principal == self.handler.principal


class BaseHandlerXSRFTestCase(unittest.TestCase):
    """Test the ``BaseHandler`` XSRF."""

    def setUp(self):
        self.options = {"XSRF_NAME": "_x"}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {}}
        self.mock_request.root_path = "my_site/"
        self.mock_request.cookies = {}
        self.handler = handler_factory(BaseHandler, self.mock_request)
        assert isinstance(self.handler, BaseHandler)

    def test_getxsrf_cookie_not_available(self):
        """XSRF cookie was not supplied with request."""
        self.options.update(
            {
                "HTTP_COOKIE_DOMAIN": None,
                "HTTP_COOKIE_SAMESITE": None,
                "HTTP_COOKIE_SECURE": True,
            }
        )
        patcher = patch.object(base, "shrink_uuid")
        mock_shrink_uuid = patcher.start()
        mock_shrink_uuid.return_value = "xsrf"
        assert self.handler.getxsrf_token() == "xsrf"
        patcher.stop()
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_x"
        assert cookie.value == "xsrf"

    def test_getxsrf_cookie(self):
        """XSRF cookie was not supplied with request."""
        self.mock_request.cookies["_x"] = "xsrf"
        assert self.handler.getxsrf_token() == "xsrf"
        assert self.handler.xsrf_token == "xsrf"

    def test_del_xsrf_cookie(self):
        """delxsrf_token."""
        self.options.update(
            {
                "HTTP_COOKIE_DOMAIN": None,
                "HTTP_COOKIE_SAMESITE": None,
                "HTTP_COOKIE_SECURE": True,
                "HTTP_COOKIE_HTTPONLY": True,
            }
        )
        self.handler.delxsrf_token()
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_x"

    def test_validate_xsrf_token_not_in_form(self):
        """validate_xsrf_token but it is missing in form
        submitted.
        """
        self.options.update(
            {
                "HTTP_COOKIE_DOMAIN": None,
                "HTTP_COOKIE_SAMESITE": None,
                "HTTP_COOKIE_SECURE": True,
                "HTTP_COOKIE_HTTPONLY": True,
            }
        )
        self.mock_request.form = {}
        assert not self.handler.validate_xsrf_token()
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_x"
        assert cookie.value is None

    def test_validate_xsrf_token_no_match(self):
        """form token does not match cookie value."""
        self.mock_request.cookies["_x"] = "pK8vVOmIT1y_1jUceSmbdA"
        self.mock_request.form = {"_x": ["x"]}
        assert not self.handler.validate_xsrf_token()

    def test_validate_xsrf_token_invalid_uuid(self):
        """validate_xsrf_token there is match but it is not valid
        uuid value.
        """
        self.mock_request.cookies["_x"] = "x"
        self.mock_request.form = {"_x": ["x"]}
        assert not self.handler.validate_xsrf_token()

    def test_validate_xsrf_token(self):
        """validate_xsrf_token."""
        self.mock_request.cookies["_x"] = "pK8vVOmIT1y_1jUceSmbdA"
        self.mock_request.form = {"_x": ["pK8vVOmIT1y_1jUceSmbdA"]}
        assert self.handler.validate_xsrf_token()

    def test_xsrf_widget(self):
        """xsrf_widget."""
        self.mock_request.cookies["_x"] = "xsrf"
        widget = self.handler.xsrf_widget()
        assert widget == '<input type="hidden" name="_x" value="xsrf" />'


class BaseHandlerResibmissionTestCase(unittest.TestCase):
    """Test the ``BaseHandler`` resubmission."""

    def setUp(self):
        self.options = {"RESUBMISSION_NAME": "_r"}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {}}
        self.mock_request.root_path = "my_site/"
        self.mock_request.cookies = {}
        self.handler = handler_factory(BaseHandler, self.mock_request)
        assert isinstance(self.handler, BaseHandler)

    def test_getresubmission_not_supplied(self):
        """XSRF cookie was not supplied with request."""
        self.options.update(
            {
                "HTTP_COOKIE_DOMAIN": None,
                "HTTP_COOKIE_SAMESITE": None,
                "HTTP_COOKIE_SECURE": True,
                "HTTP_COOKIE_HTTPONLY": True,
            }
        )
        assert self.handler.getresubmission() == "0"
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_r"
        assert cookie.value == "0"

    def test_getresubmission(self):
        """XSRF cookie supplied with request."""
        self.mock_request.cookies["_r"] = "100"
        assert self.handler.getresubmission() == "100"
        assert self.handler.resubmission == "100"

    def test_delresubmission(self):
        """delete resubmission cookie."""
        self.options.update(
            {
                "HTTP_COOKIE_DOMAIN": None,
                "HTTP_COOKIE_SAMESITE": None,
                "HTTP_COOKIE_SECURE": True,
                "HTTP_COOKIE_HTTPONLY": True,
            }
        )
        self.mock_request.cookies["_r"] = "100"
        self.handler.delresubmission()
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_r"
        assert cookie.value is None

    def test_validate_resubmission_ajax(self):
        """validate_resubmission in ajax request."""
        self.mock_request.ajax = True
        self.mock_request.cookies["_r"] = "123"
        self.mock_request.form = {"_r": ["123"]}
        assert self.handler.validate_resubmission()

    def test_validate_resubmission_form_value_missing(self):
        """form value is missing."""
        self.mock_request.ajax = False
        self.mock_request.form = {}
        assert not self.handler.validate_resubmission()

    def test_validate_resubmission_no_match(self):
        """form value does not match one in cookie."""
        self.mock_request.ajax = False
        self.mock_request.cookies["_r"] = "2"
        self.mock_request.form = {"_r": ["1"]}
        assert not self.handler.validate_resubmission()

    def test_validate_resubmission_counter_not_int(self):
        """counter is not valid integer value."""
        self.options.update(
            {
                "HTTP_COOKIE_DOMAIN": None,
                "HTTP_COOKIE_SAMESITE": None,
                "HTTP_COOKIE_SECURE": True,
                "HTTP_COOKIE_HTTPONLY": True,
            }
        )
        self.mock_request.ajax = False
        self.mock_request.cookies["_r"] = "x"
        self.mock_request.form = {"_r": ["x"]}
        assert not self.handler.validate_resubmission()
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_r"
        assert cookie.value == "0"

    def test_validate_resubmission(self):
        """validate_resubmission."""
        self.options.update(
            {
                "HTTP_COOKIE_DOMAIN": None,
                "HTTP_COOKIE_SAMESITE": None,
                "HTTP_COOKIE_SECURE": True,
                "HTTP_COOKIE_HTTPONLY": True,
            }
        )
        self.mock_request.ajax = False
        self.mock_request.cookies["_r"] = "247"
        self.mock_request.form = {"_r": ["247"]}
        assert self.handler.validate_resubmission()
        assert len(self.handler.cookies) == 1
        cookie = self.handler.cookies[0]
        assert cookie.name == "_r"
        assert cookie.value == "248"

    def test_resubmission_widget(self):
        """resubmission_widget."""
        self.mock_request.ajax = False
        self.mock_request.cookies["_r"] = "123"
        widget = self.handler.resubmission_widget()
        assert widget == '<input type="hidden" name="_r" value="123" />'

    def test_resubmission_ajax(self):
        """resubmission_widget in ajax request."""
        self.mock_request.ajax = True
        self.mock_request.cookies["_r"] = "123"
        widget = self.handler.resubmission_widget()
        assert widget == ""


class RedirectRouteHandlerTestCase(unittest.TestCase):
    """Test the ``RedirectRouteHandler``."""

    def setUp(self):
        mock_path_for = Mock(return_value="welcome")
        self.options = {"path_for": mock_path_for}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {}}
        self.mock_request.method = "GET"
        self.mock_request.root_path = "my_site/"
        self.mock_request.urlparts = urlparts(
            scheme="https", netloc="python.org"
        )
        self.handler = handler_factory(
            RedirectRouteHandler, self.mock_request, "default"
        )
        assert isinstance(self.handler, RedirectRouteHandler)

    def test_redirect_http_get(self):
        """get."""
        self.mock_request.ajax = False
        response = self.handler.get()
        assert response.status_code == 302
        assert response.headers[-1][1] == "https://python.org/my_site/welcome"

    def test_redirect_http_get_ajax(self):
        """get in ajax request."""
        self.mock_request.ajax = True
        response = self.handler.get()
        assert response.status_code == 207
        assert response.headers[-1][1] == "https://python.org/my_site/welcome"

    def test_redirect_http_post(self):
        """post."""
        self.mock_request.ajax = False
        response = self.handler.post()
        assert response.status_code == 302
        assert response.headers[-1][1] == "https://python.org/my_site/welcome"

    def test_redirect_http_post_ajax(self):
        """post in ajax request."""
        self.mock_request.ajax = True
        response = self.handler.post()
        assert response.status_code == 207
        assert response.headers[-1][1] == "https://python.org/my_site/welcome"


class RedirectHandlerTestCase(unittest.TestCase):
    """Test the ``redirect_handler``."""

    def setUp(self):
        mock_path_for = Mock(return_value="welcome")
        self.options = {"path_for": mock_path_for}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {}}
        self.mock_request.ajax = False
        self.mock_request.root_path = "my_site/"
        self.mock_request.urlparts = urlparts(
            scheme="https", netloc="python.org"
        )

    def test_redirect_http_get(self):
        """get."""
        self.mock_request.method = "GET"
        response = redirect_handler("welcome")(self.mock_request)
        assert response.status_code == 302
        assert response.headers[-1][1] == "https://python.org/my_site/welcome"

    def test_redirect_http_post(self):
        """post."""
        self.mock_request.method = "POST"
        response = redirect_handler("welcome")(self.mock_request)
        assert response.status_code == 302
        assert response.headers[-1][1] == "https://python.org/my_site/welcome"


class PermanentRedirectHandlerTestCase(unittest.TestCase):
    """Test the ``permanent_redirect_handler``."""

    def setUp(self):
        mock_path_for = Mock(return_value="welcome")
        self.options = {"path_for": mock_path_for}
        self.mock_request = Mock()
        self.mock_request.options = self.options
        self.mock_request.environ = {"route_args": {}}
        self.mock_request.ajax = False
        self.mock_request.root_path = "my_site/"
        self.mock_request.urlparts = urlparts(
            scheme="https", netloc="python.org"
        )

    def test_redirect_http_get(self):
        """get."""
        self.mock_request.method = "GET"
        response = permanent_redirect_handler("welcome")(self.mock_request)
        assert response.status_code == 301
        assert response.headers[-1][1] == "https://python.org/my_site/welcome"

    def test_redirect_http_post(self):
        """post."""
        self.mock_request.method = "POST"
        response = permanent_redirect_handler("welcome")(self.mock_request)
        assert response.status_code == 301
        assert response.headers[-1][1] == "https://python.org/my_site/welcome"
