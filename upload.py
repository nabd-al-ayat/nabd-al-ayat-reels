import json, os, urllib.parse, urllib.request
import http.client
def tok():
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d))["access_token"]
t = tok(); m = json.load(open("out/meta.json"))
body = {"snippet": {"title": m["title"][:100], "description": m["description"], "tags": m["tags"], "categoryId": "22",
        "defaultLanguage": "ar"}, "status": {"privacyStatus": os.environ.get("PRIVACY", "public"), "selfDeclaredMadeForKids": False}}
req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
    json.dumps(body).encode(), {"Authorization": "Bearer " + t, "Content-Type": "application/json; charset=UTF-8",
    "X-Upload-Content-Type": "video/mp4"})
up = urllib.request.urlopen(req).headers["Location"]
r = urllib.request.Request(up, open("out/reel.mp4", "rb").read(), {"Content-Type": "video/mp4"}, method="PUT")
vid = json.load(urllib.request.urlopen(r))["id"]
print("uploaded", vid)
try:
    tr = urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
        open("out/thumb.jpg", "rb").read(), {"Authorization": "Bearer " + t, "Content-Type": "image/jpeg"}, method="POST")
    urllib.request.urlopen(tr)
except Exception as e:
    print("thumbnail skipped:", e)
