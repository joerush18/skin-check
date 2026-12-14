import argparse
import base64
import os

from flask import Flask, flash, redirect, render_template, request, url_for

from model_inference import load_model, predict
from recommendation_engine import get_recommendation

app = Flask(__name__, template_folder="Templates")
app.secret_key = os.environ.get("SECRET_KEY", "skin-test-dev-secret")
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # reject >10 MB uploads before reading them

MODEL_PATH = "best_skin_model_8class.pth"

try:
    model = load_model(MODEL_PATH)
    print(f"Model loaded from {MODEL_PATH}")
except FileNotFoundError as e:
    model = None
    print(f"WARNING: {e}")


@app.route("/")
def index():
    return render_template("index.html")


@app.errorhandler(413)
def too_large(_):
    flash("File too large. Maximum size is 10 MB.")
    return redirect(url_for("index"))


@app.route("/analyze", methods=["POST"])
def analyze():
    if model is None:
        flash("Model not loaded. Place best_skin_model_8class.pth in the project root.")
        return redirect(url_for("index"))

    file = request.files.get("skin_image")
    if not file or file.filename == "":
        flash("Please select an image before submitting.")
        return redirect(url_for("index"))

    allowed = {"png", "jpg", "jpeg", "webp"}
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in allowed:
        flash("Unsupported file type. Please upload PNG, JPG, JPEG, or WEBP.")
        return redirect(url_for("index"))

    image_bytes = file.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        flash("File too large. Maximum size is 10 MB.")
        return redirect(url_for("index"))

    result = predict(model, image_bytes)
    recommendation = get_recommendation(result["predicted_class"])

    mime = file.content_type or "image/jpeg"
    preview_uri = f"data:{mime};base64,{base64.b64encode(image_bytes).decode()}"

    return render_template(
        "result.html",
        prediction=result,
        recommendation=recommendation,
        preview_uri=preview_uri,
    )



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    app.run(debug=True, port=args.port)
