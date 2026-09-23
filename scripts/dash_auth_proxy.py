import os, sys, base64, urllib.request, urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler

auth_file = os.path.expanduser('~/AntiVavilon/.dash_auth')
creds = {}
if os.path.exists(auth_file):
    with open(auth_file) as f:
        for line in f:
            if '=' in line:
                k, v = line.strip().split('=', 1)
                creds[k] = v

VALID_USER = creds.get('USER', 'admin')
VALID_PASS = creds.get('PASS', 'secret')
TARGET_URL = "http://127.0.0.1:8080"

class AuthProxyHandler(BaseHTTPRequestHandler):
    def do_AUTHHEAD(self):
        self.send_response(401)
        self.send_header('WWW-Authenticate', 'Basic realm="AntiVavilon Dashboard"')
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(b'401 Unauthorized')

    def check_auth(self):
        auth_header = self.headers.get('Authorization')
        if not auth_header:
            return False
        try:
            auth_type, encoded = auth_header.split(' ', 1)
            if auth_type.lower() != 'basic':
                return False
            decoded = base64.b64decode(encoded).decode('utf-8')
            u, p = decoded.split(':', 1)
            return u == VALID_USER and p == VALID_PASS
        except Exception:
            return False

    def do_HEAD(self):
        if not self.check_auth():
            self.do_AUTHHEAD()
            return
        self.proxy_request('HEAD')

    def do_GET(self):
        if not self.check_auth():
            self.do_AUTHHEAD()
            return
        self.proxy_request('GET')

    def do_POST(self):
        if not self.check_auth():
            self.do_AUTHHEAD()
            return
        self.proxy_request('POST')

    def proxy_request(self, method):
        url = f"{TARGET_URL}{self.path}"
        body = None
        if 'Content-Length' in self.headers:
            length = int(self.headers['Content-Length'])
            body = self.rfile.read(length)

        headers = {k: v for k, v in self.headers.items() if k.lower() != 'authorization'}
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req) as resp:
                self.send_response(resp.status)
                for k, v in resp.getheaders():
                    self.send_header(k, v)
                self.end_headers()
                if method != 'HEAD':
                    self.wfile.write(resp.read())
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self.end_headers()
            if method != 'HEAD':
                self.wfile.write(e.read())
        except Exception as err:
            self.send_response(502)
            self.end_headers()
            if method != 'HEAD':
                self.wfile.write(f"Bad Gateway: {err}".encode())

if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1', 8081), AuthProxyHandler)
    server.serve_forever()
