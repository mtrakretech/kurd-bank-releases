"""Waits until App Store Connect has processed the build BUILD of the app APP_ID."""
import json, os, ssl, sys, time, urllib.request
import certifi, jwt

key = open(sys.argv[1]).read()
tls = ssl.create_default_context(cafile=certifi.where())


def ask(path):
    now = int(time.time())
    token = jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 600, "aud": "appstoreconnect-v1"}, key, "ES256", {"kid": os.environ["ASC_KEY_ID"]})
    r = urllib.request.Request("https://api.appstoreconnect.apple.com/v1/" + path, headers={"Authorization": "Bearer " + token})
    return json.load(urllib.request.urlopen(r, context=tls, timeout=30))


for _ in range(80):
    try:
        found = ask(f"builds?filter[app]={os.environ['APP_ID']}&filter[version]={os.environ['BUILD']}")["data"]
        state = found[0]["attributes"]["processingState"] if found else "not there yet"
    except OSError as e:
        state = f"no answer ({type(e).__name__})"
    print(state, flush=True)
    if state == "VALID":
        sys.exit(0)
    if state in ("FAILED", "INVALID"):
        sys.exit(1)
    time.sleep(20)
sys.exit("Apple is still processing the build")
