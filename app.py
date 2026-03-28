from flask import Flask, request, Response
import requests, os

app = Flask(__name__)
CURRENT_URL = {"url": ""}

@app.route("/update", methods=["POST"])
def update():
    data = request.json
    if data.get("secret") == os.environ.get("SECRET", "changeme"):
        CURRENT_URL["url"] = data["url"].rstrip("/")
        return {"ok": True, "url": CURRENT_URL["url"]}
    return {"error": "bad secret"}, 403

@app.route("/status")
def status():
    return {"url": CURRENT_URL["url"], "alive": bool(CURRENT_URL["url"])}

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def proxy(path):
    target = CURRENT_URL["url"]
    if not target:
        return "No Kaggle backend is running right now.", 503
    try:
        resp = requests.request(
            method=request.method,
            url=f"{target}/{path}",
            headers={k: v for k, v in request.headers if k != "Host"},
            data=request.get_data(),
            params=request.args,
            allow_redirects=False,
            timeout=120,
            stream=True
        )
        return Response(
            resp.iter_content(chunk_size=8192),
            status=resp.status_code,
            headers=dict(resp.headers)
        )
    except Exception as e:
        return f"Proxy error: {str(e)}", 502

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
