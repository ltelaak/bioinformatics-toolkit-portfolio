#!/usr/bin/env python3
"""Serve the practical's web application on this machine.

On the teaching server every page, stylesheet and CGI script sat side by side
in one directory. In this repository the same files are sorted by assignment,
so the links between the pages do not resolve on their own.

This script rebuilds the server's flat layout in a temporary directory of
symlinks and serves it, so the site behaves as it did originally: start at
mainWebsite.html and click through to the tools.

    python3 Solution3/GOR_HTML/serve_local.py

The GOR prediction needs the jars, so run ./build.sh once beforehand. The
server listens on localhost only.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from http.server import HTTPServer, SimpleHTTPRequestHandler

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

# Directories whose web files made up the original site, in the order they are
# linked into the flat document root. Earlier entries win on a name clash.
WEB_DIRS = [
    "Solution1/Assignment3",
    "Solution3/GOR_HTML",
    "Solution3/Alignment/html",
    "Solution1/Assignment5",
    "Solution1/Assignment6",
    "Solution1/Assignment7",
    "Solution1/Assignment8",
    "Solution1/Assignment10",
    "Solution2/Assignment9",
    "Solution2/Assignment14",
]

WEB_SUFFIXES = (".html", ".css", ".js", ".png", ".jpg", ".jpeg", ".gif", ".svg",
                ".cgi", ".txt")

SCRIPT_SUFFIXES = (".py", ".cgi")

# Scripts the pages post to. Other .py files in those folders are library or
# command-line code and are not exposed.
CGI_SCRIPTS = {
    "gor_cgi.py",
    "spkeywordCGI.py",
    "acsearchCGI.py",
    "psscan.cgi",
    "genome2orfCGI.py",
    "genome_length_cgi.py",
    "homstrad_lookup_cgi.py",
}

# The finished navigation in alignment.html points at a "task_1,2_cgi"
# directory and at names the files carried on the server, while css/main.css
# and index.html are referenced from the alignment pages. Recreate those paths
# so the links between the pages resolve.
EXTRA_PATHS = {
    "task_1,2_cgi/spkeyword.html": "spkeyword.html",
    "task_1,2_cgi/acsearch_cgi.py": "acsearchCGI.py",
    "task_1,2_cgi/genome2orf_cgi.py": "genome2orfCGI.py",
    "task_1,2_cgi/genome_length_cgi.py": "genome_length_cgi.py",
    "task_1,2_cgi/psscan_cgi.py": "psscan.cgi",
    "task_1,2_cgi/homstrad_lookup_cgi.py": "homstrad_lookup_cgi.py",
    "css/main.css": "main.css",
    "index.html": "mainWebsite.html",
}


def build_document_root():
    """Link the web files of every assignment into one flat directory."""
    root = tempfile.mkdtemp(prefix="gor-site-")
    linked = {}

    for relative in WEB_DIRS:
        directory = os.path.join(REPO, relative)
        if not os.path.isdir(directory):
            continue
        for name in sorted(os.listdir(directory)):
            source = os.path.join(directory, name)
            if name in linked:
                continue
            is_web_file = name.endswith(WEB_SUFFIXES) or name in CGI_SCRIPTS
            is_asset_dir = os.path.isdir(source) and name in ("model_files", "images")
            if not (is_web_file or is_asset_dir):
                continue
            os.symlink(source, os.path.join(root, name))
            linked[name] = source

    for served_as, actual in EXTRA_PATHS.items():
        if actual not in linked or served_as in linked:
            continue
        destination = os.path.join(root, served_as)
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        os.symlink(linked[actual], destination)
        linked[served_as] = linked[actual]

    return root, linked


class SiteHandler(SimpleHTTPRequestHandler):
    document_root = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=self.document_root, **kwargs)

    def do_POST(self):
        name = self.path.split("?")[0].lstrip("/")
        if os.path.basename(name) not in CGI_SCRIPTS and name not in EXTRA_PATHS:
            self.send_error(404, "No such form handler: %s" % name)
            return

        target = os.path.realpath(os.path.join(self.document_root, name))
        if not os.path.exists(target):
            self.send_error(404, "%s is not part of this repository" % name)
            return

        length = self.headers.get("Content-Length", "0")
        body = self.rfile.read(int(length)) if length.isdigit() else b""

        environment = dict(os.environ)
        environment.update({
            "REQUEST_METHOD": "POST",
            "CONTENT_TYPE": self.headers.get("Content-Type", ""),
            "CONTENT_LENGTH": length,
            "QUERY_STRING": "",
            # The CGI scripts import helpers from next to themselves.
            "PYTHONPATH": os.path.dirname(target) + os.pathsep
                          + environment.get("PYTHONPATH", ""),
        })

        result = subprocess.run(
            [sys.executable, target],
            input=body,
            capture_output=True,
            cwd=os.path.dirname(target),
            env=environment,
        )

        page = result.stdout
        if result.returncode != 0:
            page += (b"<h2>Das Skript ist abgebrochen</h2><pre>"
                     + result.stderr.decode("utf-8", "replace").encode("utf-8")
                     + b"</pre>")

        # The scripts print their own Content-type line; HTTP is handled here.
        if page.startswith(b"Content-type:"):
            page = page.split(b"\n", 1)[1].lstrip(b"\n")

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--list", action="store_true",
                        help="list the pages that will be served and exit")
    arguments = parser.parse_args()

    root, linked = build_document_root()

    if arguments.list:
        for name in sorted(linked):
            print("%-28s %s" % (name, os.path.relpath(linked[name], REPO)))
        shutil.rmtree(root)
        return

    jars = os.path.join(REPO, "Solution3", "finaljars")
    missing = [name for name in ("predict.jar", "train.jar", "validateGor.jar")
               if not os.path.exists(os.path.join(jars, name))]
    if missing:
        print("Missing jars: %s" % ", ".join(missing), file=sys.stderr)
        print("Run ./build.sh first; the GOR pages need them.", file=sys.stderr)

    SiteHandler.document_root = root
    server = HTTPServer(("127.0.0.1", arguments.port), SiteHandler)
    print("Serving %d pages and scripts" % len(linked))
    print("Open http://localhost:%d/mainWebsite.html" % arguments.port)
    print("Stop with Ctrl+C")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
