from flask import Flask, request, redirect
import os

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
def redirect_to_backend(path):
    target = CURRENT_URL["url"]
    if not target:
        return "No Kaggle backend is running right now.", 503
    if path:
        return redirect(f"{target}/{path}", code=302)
    return redirect(target, code=302)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)