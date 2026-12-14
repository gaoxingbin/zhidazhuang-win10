from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import os, webbrowser
from pathlib import Path
os.chdir(Path(__file__).resolve().parent / 'dist')
with ThreadingHTTPServer(('127.0.0.1', 18513), SimpleHTTPRequestHandler) as server:
    url = 'http://127.0.0.1:18513/'
    print(url, flush=True)
    webbrowser.open(url)
    server.serve_forever()
