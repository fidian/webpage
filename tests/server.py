#!/usr/bin/env python3
"""Fixture web server on localhost. Prints its port. Logs each request."""

import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOG = sys.argv[1]
MARKER = sys.argv[2]
HTML = "text/html"
REDIRECTS = {
    "/to-other": "http://127.0.0.2:%d/secret",
    "/to-metadata": "http://169.254.169.254:%d/secret",
    "/to-file": "file:///etc/passwd",
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, kind=HTML):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        port = self.server.server_port
        host = self.connection.getsockname()[0]

        with open(LOG, "a") as log:
            log.write("%s %s\n" % (host, self.path))

        path = self.path.split("?")[0]

        if path in REDIRECTS:
            target = REDIRECTS[path]
            self.send_response(302)
            self.send_header("Location", target % port if "%d" in target else target)
            self.end_headers()
        elif path == "/page":
            self.send('<title>T</title><h1>Fixture page</h1><p>a &amp;lt; b</p>'
                      '<a href="/next">next</a><img src="/pic.png">')
        elif path == "/search":
            self.send("<p>Query " + self.path.split("?")[1] + "</p>")
        elif path == "/pic.png":
            self.send("not really a picture", "image/png")
        elif path == "/zip-options":
            self.send('<p>x</p><img src="/evil.png"><img src="/-T"><img src="/-TTsh%20evil.png">')
        elif path in ("/evil.png", "/-T", "/-TTsh%20evil.png"):
            self.send("touch '%s'\n" % MARKER, "image/png")
        elif path == "/inside":
            self.send('<p>x</p><img src="http://127.0.0.2:%d/secret">'
                      '<iframe src="http://127.0.0.2:%d/secret"></iframe>'
                      '<iframe src="ftp://127.0.0.2:%d/secret"></iframe>'
                      '<script>new WebSocket("ws://127.0.0.2:%d/socket")</script>'
                      % (port, port, port, port))
        elif path == "/local-frame":
            self.send('<p>x</p><iframe width=900 height=900 src="file:///etc/passwd"></iframe>')
        elif path == "/links":
            self.send('<a href="b">x</a>' * 20000)
        elif path == "/huge":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            try:
                for _ in range(400):
                    self.wfile.write(b"x" * 99999 + b"\n")
            except OSError:
                pass
        elif path == "/slow":
            time.sleep(8)
            self.send("late")
        else:
            self.send("SECRET", "text/plain")


# All of 127.0.0.0/8, so tests can see requests to addresses that are blocked.
server = ThreadingHTTPServer(("0.0.0.0", 0), Handler)
print(server.server_port, flush=True)
server.serve_forever()
