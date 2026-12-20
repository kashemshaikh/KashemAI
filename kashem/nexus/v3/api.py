"""Local JSON plugin API with mandatory bearer auth for non-loopback binds."""
from __future__ import annotations

from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import hmac
import ipaddress
import json

from .sdk import PluginRegistry

_MAX_BODY_BYTES = 65_536
_MIN_REMOTE_TOKEN_LENGTH = 32


def _is_loopback_host(host: str) -> bool:
    normalized = host.strip().lower().strip("[]")
    if normalized == "localhost":
        return True
    try:
        return ipaddress.ip_address(normalized).is_loopback
    except ValueError:
        # Treat arbitrary hostnames as remotely reachable unless explicitly
        # bound to localhost. This is intentionally fail-closed.
        return False


def _valid_bearer_header(header: str, token: str | None) -> bool:
    if token is None:
        return True
    scheme, separator, supplied = header.partition(" ")
    return bool(separator and scheme.lower() == "bearer" and supplied) and hmac.compare_digest(
        supplied.encode("utf-8"), token.encode("utf-8")
    )


def serve_api(registry: PluginRegistry, host: str = "127.0.0.1", port: int = 8765,
              token: str | None = None):
    """Serve the plugin API.

    Non-loopback binds require a strong bearer token. When a token is supplied
    for a loopback bind, it is enforced there too. TLS should be terminated by
    a trusted reverse proxy before exposing this API outside a development LAN.
    """
    if not _is_loopback_host(host):
        if not isinstance(token, str) or len(token) < _MIN_REMOTE_TOKEN_LENGTH:
            raise ValueError(
                f"non-loopback API binds require a bearer token of at least {_MIN_REMOTE_TOKEN_LENGTH} characters"
            )
    if token is not None and (not isinstance(token, str) or len(token) < _MIN_REMOTE_TOKEN_LENGTH):
        raise ValueError(f"API token must contain at least {_MIN_REMOTE_TOKEN_LENGTH} characters")

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, payload: dict):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _authorized(self) -> bool:
            valid = _valid_bearer_header(self.headers.get("Authorization", ""), token)
            if not valid:
                self._send(401, {"error": "unauthorized"})
            return valid

        def do_GET(self):
            if not self._authorized():
                return
            if self.path != "/plugins":
                return self._send(404, {"error": "not found"})
            self._send(200, {"plugins": registry.list()})

        def do_POST(self):
            if not self._authorized():
                return
            if self.path != "/invoke":
                return self._send(404, {"error": "not found"})
            try:
                raw_length = self.headers.get("Content-Length")
                if raw_length is None:
                    return self._send(411, {"error": "content length required"})
                n = int(raw_length)
                if n < 0:
                    return self._send(400, {"error": "invalid content length"})
                if n > _MAX_BODY_BYTES:
                    return self._send(413, {"error": "payload too large"})
                data = json.loads(self.rfile.read(n).decode("utf-8"))
                if not isinstance(data, dict):
                    return self._send(400, {"error": "JSON object required"})
                plugin = data.get("plugin")
                args = data.get("args", {})
                if not isinstance(plugin, str) or not plugin.strip() or not isinstance(args, dict):
                    return self._send(400, {"error": "plugin must be a string and args must be an object"})
                result = registry.call(plugin, **args)
                self._send(200, {"result": result})
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError, KeyError):
                self._send(400, {"error": "invalid request"})
            except Exception:
                # Do not disclose plugin exceptions or local implementation details.
                self._send(500, {"error": "plugin invocation failed"})

        def log_message(self, *_args):
            pass

    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    server.serve_forever()
