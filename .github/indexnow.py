"""Notifica o IndexNow depois do FTP. Usa somente URLs públicas do sitemap."""
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.request import Request, urlopen
from xml.etree import ElementTree

HOST = "www.serraseformas.com.br"
ROOT = f"https://{HOST}/"
KEY = "3614b7ccebff2c8d8711236ac3109a30"
KEY_FILE = KEY + ".txt"


def pages(xml):
    result = {}
    for elem in ElementTree.fromstring(xml).findall("{*}url/{*}loc"):
        url = elem.text.strip()
        if url.startswith(ROOT) and not any(c in url for c in "?#"):
            path = url[len(ROOT):]
            if path.endswith("/") or not path:
                path += "index.html"
            if path.endswith(".html"):
                result[path] = url
    return result


def select(old, new, changed):
    urls = set(old.values()) ^ set(new.values())
    urls.update(new[path] for path in changed if path in new)
    if KEY_FILE in changed:
        urls.add(ROOT)
    return sorted(urls)


def git(*args):
    return subprocess.check_output(["git", *args])


def notify(urls):
    if not urls:
        print("Nenhuma página pública alterada.")
        return
    for attempt in range(4):
        try:
            with urlopen(ROOT + KEY_FILE, timeout=12) as response:
                if response.status == 200 and response.read(256).strip() == KEY.encode():
                    break
        except OSError:
            pass
        if attempt == 3:
            raise RuntimeError("Chave pública indisponível. Envio cancelado.")
        time.sleep(5)
    data = json.dumps(dict(host=HOST, key=KEY, urlList=urls)).encode()
    request = Request("https://api.indexnow.org/indexnow", data=data,
                      headers={"Content-Type": "application/json; charset=utf-8"})
    with urlopen(request, timeout=25) as response:
        if response.status not in (200, 202):
            raise RuntimeError(f"IndexNow HTTP {response.status}")
        print(f"IndexNow HTTP {response.status}: {len(urls)} URL(s)", *urls, sep="\n")
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            print(f"IndexNow HTTP {response.status} · {len(urls)} URL(s)", file=summary)


if __name__ == "__main__":
    before = os.environ["BEFORE"]
    git("fetch", "--no-tags", "--depth=1", "origin", before)
    old = pages(git("show", before + ":sitemap.xml"))
    new = pages(Path("sitemap.xml").read_bytes())
    changed = git("diff", "--name-only", "-z", before, "HEAD").decode().split("\0")
    notify(select(old, new, changed))
