"""Opens the studio in the browser. Usage: python studio/serve.py [port]"""
import functools, http.server, os, sys, threading, webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".json": "application/json"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")  # a recipe saved in an editor shows on the next reload
        super().end_headers()

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    address = f"http://localhost:{port}/studio/index.html"
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=ROOT)) as server:
        print(f"Studio: {address}  (Ctrl+C stops it)")
        threading.Timer(0.5, webbrowser.open, [address]).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
