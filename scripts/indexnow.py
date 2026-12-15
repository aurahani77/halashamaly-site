"""Tell Bing and other IndexNow engines about pages that changed in the last commit.
Run after a push:  python3 scripts/indexnow.py   (never fails the build)
The key file (d891ad2ba3792dd101cab2c17e7ee38d.txt in the site root) proves we own the site; it is public by design."""
import json, subprocess, sys, urllib.request
HOST = "halashamaly.com"
KEY = "d891ad2ba3792dd101cab2c17e7ee38d"
def urls():
    out = subprocess.run(["git", "diff", "--name-only", "HEAD~1", "HEAD"], capture_output=True, text=True).stdout.split()
    res = []
    for f in out:
        if not f.endswith(".html"): continue
        if f.endswith("index.html"): u = f[:-10]
        else: u = f[:-5]
        res.append(f"https://{HOST}/{u}".rstrip("/") if u else f"https://{HOST}/")
    return sorted(set(res))
def main():
    lst = urls()
    if "--dry" in sys.argv or not lst:
        print(lst); return
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": lst[:9000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/IndexNow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        print("IndexNow", urllib.request.urlopen(req, timeout=30).status, len(lst), "urls")
    except Exception as e:
        print("IndexNow skipped:", e)
main()
