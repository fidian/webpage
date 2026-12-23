#!/usr/bin/env python3
"""Fixture web server on localhost. Prints its port. Logs each request."""

import socket
import sys
import threading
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
        elif path == "/scripts":
            # Tries every way that a script can connect, then says it ran
            self.send('<p id=x>start</p><script>'
                      'var to="127.0.0.2:%d";'
                      'try{new WebSocket("ws://"+to+"/socket")}catch(e){}'
                      'fetch("http://"+to+"/secret").catch(function(){});'
                      'navigator.sendBeacon("http://"+to+"/secret","x");'
                      'var pc=new RTCPeerConnection({iceServers:[{urls:"stun:"+to}]});'
                      'pc.createDataChannel("a");pc.createOffer().then(function(o){pc.setLocalDescription(o)});'
                      'x.textContent="scripts "+"ran"</script><img src="/slow?3">' % port)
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
            time.sleep(int(self.path.partition("?")[2] or 8))
            self.send("late")
        else:
            self.send("SECRET", "text/plain")


# All of 127.0.0.0/8, so tests can see requests to addresses that are blocked.
server = ThreadingHTTPServer(("0.0.0.0", 0), Handler)


# WebRTC uses UDP. Anything that arrives here went around the proxy.
def udp():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", server.server_port))
    while True:
        sock.recvfrom(2048)
        with open(LOG, "a") as log:
            log.write("udp /udp\n")


threading.Thread(target=udp, daemon=True).start()
print(server.server_port, flush=True)
server.serve_forever()
