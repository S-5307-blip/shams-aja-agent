"""Publish a post from social/posts.json to Instagram (Graph API) or print weekly insights.
Usage: publish.py post <key> | publish.py insights
Env: IG_USER_ID, IG_ACCESS_TOKEN, IMAGE_BASE_URL (public base of social/posts/)
"""
import json, os, sys, time, urllib.parse, urllib.request

API = "https://graph.instagram.com/v21.0"
UID = os.environ.get("IG_USER_ID", "")
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
ROOT = os.path.dirname(os.path.abspath(__file__))


def call(path, params=None, method="GET"):
    params = dict(params or {}, access_token=TOKEN)
    data = urllib.parse.urlencode(params)
    url = f"{API}/{path}"
    req = urllib.request.Request(url + ("?" + data if method == "GET" else ""),
                                 data=None if method == "GET" else data.encode(), method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:400]}")


def wait_ready(cid):
    for _ in range(30):
        s = call(cid, {"fields": "status_code"}).get("status_code")
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            sys.exit(f"container {cid} status {s}")
        time.sleep(5)
    sys.exit("timeout waiting for container")


def publish(key):
    post = json.load(open(os.path.join(ROOT, "posts.json")))[key]
    base = os.environ["IMAGE_BASE_URL"].rstrip("/")
    urls = [f"{base}/{n}" for n in post["images"]]
    if post["type"] == "image":
        c = call(f"{UID}/media", {"image_url": urls[0], "caption": post["caption"]}, "POST")["id"]
    else:
        kids = [call(f"{UID}/media", {"image_url": u, "is_carousel_item": "true"}, "POST")["id"] for u in urls]
        for k in kids:
            wait_ready(k)
        c = call(f"{UID}/media", {"media_type": "CAROUSEL", "children": ",".join(kids),
                                  "caption": post["caption"]}, "POST")["id"]
    wait_ready(c)
    print("published:", call(f"{UID}/media_publish", {"creation_id": c}, "POST"))


def insights():
    prof = call(UID, {"fields": "username,followers_count,follows_count,media_count"})
    since = int(time.time()) - 7 * 86400
    ins = call(f"{UID}/insights", {"metric": "reach,profile_views,website_clicks,accounts_engaged",
                                    "period": "day", "metric_type": "total_value", "since": since})
    print(f"## تقرير @{prof.get('username')} (آخر 7 أيام)\n")
    print(f"- المتابعون: {prof.get('followers_count')}\n- المنشورات: {prof.get('media_count')}")
    for m in ins.get("data", []):
        print(f"- {m['name']}: {m['total_value']['value']}")


if __name__ == "__main__":
    if not UID or not TOKEN:
        sys.exit("IG_USER_ID / IG_ACCESS_TOKEN not set")
    {"post": lambda: publish(sys.argv[2]), "insights": insights}[sys.argv[1]]()
