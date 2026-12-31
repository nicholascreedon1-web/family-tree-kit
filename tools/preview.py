#!/usr/bin/env python3
"""Look at the finished site on this computer. It starts a small web server in the background and returns at once.

  python3 tools/preview.py            show public/, and print the address
  python3 tools/preview.py --stop     stop the server

Only this computer can open the address. If you work on another machine than the person, such as a cloud copy, show them the
file family-tree.html, which needs no server, or the screenshots in scratch/app-check/."""
import functools, http.server, json, os, secrets, subprocess, sys, threading, time, urllib.request
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = B + "/scratch/preview.json"


def serve():
    key = secrets.token_hex(8)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            if self.path != "/stop-" + key:
                return super().do_GET()
            self.send_response(204)
            self.end_headers()
            threading.Thread(target=self.server.shutdown).start()
    for port in [*range(8000, 8020), 0]:
        try:
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Quiet, directory=B + "/public"))
            break
        except OSError:
            continue
    with open(NOTE, "w") as f:
        json.dump({"port": srv.server_port, "key": key}, f)
    srv.serve_forever()


def stop():
    try:
        with open(NOTE) as f:
            n = json.load(f)
        urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{n['port']}/stop-{n['key']}", timeout=5).close()
        found = True
    except (OSError, ValueError, KeyError):
        found = False
    if os.path.exists(NOTE):
        os.remove(NOTE)
    return found


def main():
    if sys.argv[1:] == ["--serve"]:
        return serve()
    was = stop()
    if sys.argv[1:] == ["--stop"]:
        return print("Stopped." if was else "It was not running.")
    if sys.argv[1:]:
        sys.exit(__doc__)
    if not os.path.isfile(B + "/public/index.html"):
        sys.exit("There is no public/ yet. Run python3 tools/build.py --publish first.")
    os.makedirs(B + "/scratch", exist_ok=True)
    away = {"creationflags": 0x00000008 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "--serve"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **away)
    for _ in range(50):
        time.sleep(.1)
        if os.path.exists(NOTE):
            try:
                with open(NOTE) as f:
                    port = json.load(f)["port"]
            except ValueError:
                continue
            return print(f"The site is at http://localhost:{port} on this computer. Stop it with: python3 tools/preview.py --stop")
    sys.exit("The preview did not start.")


if __name__ == "__main__":
    main()
