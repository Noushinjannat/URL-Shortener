from flask import Blueprint, request, jsonify, redirect
from .models import db, URL, User
from .extensions import jwt, limiter
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
 
from flask import render_template_string


api = Blueprint("api", __name__)


@api.route("/", methods=["GET", "POST"])
def home():

    short_url = None
    message = None

    if request.method == "POST":
        original_url = request.form.get("url")
        alias = request.form.get("alias")
        expiry_days = request.form.get("expiry")

        if not original_url:
            message = "URL is required"
        else:
            short_code = alias or generate_short_code(original_url)

            existing = URL.query.filter_by(short_code=short_code).first()
            if existing:
                message = "Alias already taken"
            else:
                expiry_date = None
                if expiry_days:
                    expiry_date = datetime.utcnow() + timedelta(days=int(expiry_days))

                new_url = URL(
                    short_code=short_code,
                    original_url=original_url,
                    expiry_date=expiry_date
                )

                db.session.add(new_url)
                db.session.commit()

                short_url = f"http://127.0.0.1:5000/{short_code}"

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Public URL Shortener</title>
        <style>
            body { font-family: Arial; margin: 40px; background:#f5f5f5; }
            .container { background:white; padding:30px; border-radius:8px; width:500px; margin:auto; }
            input, textarea { width:100%; padding:8px; margin:8px 0; }
            button { padding:10px; width:100%; background:#007bff; color:white; border:none; }
            button:hover { background:#0056b3; }
            .result { margin-top:20px; padding:10px; background:#e9ffe9; }
            .error { margin-top:20px; padding:10px; background:#ffe9e9; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Free URL Shortener 🚀</h2>
            <form method="POST">
                <label>Original URL</label>
                <textarea name="url" required></textarea>

                <label>Custom Alias (optional)</label>
                <input type="text" name="alias">

                <label>Expiry Days (optional)</label>
                <input type="number" name="expiry">

                <button type="submit">Shorten URL</button>
            </form>

            {% if short_url %}
            <div class="result">
                <b>Short URL:</b><br>
                <a href="{{ short_url }}">{{ short_url }}</a>
            </div>
            {% endif %}

            {% if message %}
            <div class="error">
                {{ message }}
            </div>
            {% endif %}
        </div>
    </body>
    </html>
    """, short_url=short_url, message=message)



@api.route("/register", methods=["POST"])
def register():
    data = request.json
    user = User(
        username=data["username"],
        password=generate_password_hash(data["password"])
    )
    db.session.add(user)
    db.session.commit()
    return jsonify(msg="Registered")

@api.route("/login", methods=["POST"])
def login():
    data = request.json
    user = User.query.filter_by(username=data["username"]).first()
    if user and check_password_hash(user.password, data["password"]):
        token = create_access_token(identity=user.id)
        return jsonify(access_token=token)
    return jsonify(msg="Invalid credentials"), 401

@api.route("/shorten", methods=["POST"])
@jwt_required()
@limiter.limit("10 per minute")
def shorten():
    user_id = get_jwt_identity()
    data = request.json
    original_url = data["url"]

    short_code = data.get("alias") or generate_short_code(original_url)

    expiry_date = None
    if data.get("expiry_days"):
        expiry_date = datetime.utcnow() + timedelta(days=data["expiry_days"])

    new_url = URL(
        short_code=short_code,
        original_url=original_url,
        expiry_date=expiry_date,
        user_id=user_id
    )
    db.session.add(new_url)
    db.session.commit()

    qr_path = generate_qr(f"http://localhost:5000/{short_code}")

    return jsonify(
        short_url=f"http://localhost:5000/{short_code}",
        qr_code=qr_path
    )

@api.route("/<short_code>")
def redirect_url(short_code):
    url = URL.query.filter_by(short_code=short_code).first()
    if not url:
        return "Not Found", 404

    if url.expiry_date and datetime.utcnow() > url.expiry_date:
        return "Expired", 410

    url.clicks += 1
    db.session.commit()

    return redirect(url.original_url)
