from flask import Flask, render_template, request, redirect, url_for, session, flash
from config import SECRET_KEY
from database.db import create_table
from modules.key_generator import generate_key
from modules.encryption import encrypt_data, decrypt_data
from modules.key_storage import save_key, get_keys
from modules.key_revocation import revoke_key
from modules.key_rotation import rotate_key
from modules.authentication import login, signup, login_required

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Initialize database on startup
create_table()

# ──────────────────────────────────────────────
# Auth Routes
# ──────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login_route():
    if session.get("logged_in"):
        return redirect(url_for("home"))
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if login(username, password):
            session["logged_in"] = True
            session["username"] = username
            flash("Logged in successfully.", "success")
            return redirect(url_for("home"))
        else:
            error = "Invalid username or password."
    return render_template("login.html", error=error)

@app.route("/signup", methods=["GET", "POST"])
def signup_route():
    if session.get("logged_in"):
        return redirect(url_for("home"))
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")
        if password != confirm:
            error = "Passwords do not match."
        else:
            success, err = signup(username, password)
            if success:
                flash("Account created successfully! Please log in.", "success")
                return redirect(url_for("login_route"))
            else:
                error = err
    return render_template("signup.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("login_route"))

# ──────────────────────────────────────────────
# Main Routes (protected)
# ──────────────────────────────────────────────

@app.route("/")
@login_required
def home():
    return render_template("index.html")

@app.route("/generate", methods=["GET", "POST"])
@login_required
def generate():
    message = None
    error = None
    if request.method == "POST":
        key_name = request.form.get("key_name", "").strip()
        if not key_name:
            error = "Key name cannot be empty."
        else:
            key = generate_key()
            encrypted_key = encrypt_data(key)
            save_key(key_name, encrypted_key)
            message = f"Key '{key_name}' generated and stored successfully."
    return render_template("generate.html", message=message, error=error)

@app.route("/view")
@login_required
def view():
    keys = get_keys()
    return render_template("view_keys.html", keys=keys)

@app.route("/revoke/<int:key_id>", methods=["POST"])
@login_required
def revoke(key_id):
    success = revoke_key(key_id)
    if success:
        flash(f"Key #{key_id} has been revoked.", "success")
    else:
        flash(f"Key #{key_id} could not be revoked (already revoked or not found).", "warning")
    return redirect(url_for("view"))

@app.route("/rotate/<int:key_id>", methods=["POST"])
@login_required
def rotate(key_id):
    success = rotate_key(key_id)
    if success:
        flash(f"Key #{key_id} has been rotated. A new key has been generated.", "success")
    else:
        flash(f"Key #{key_id} not found.", "warning")
    return redirect(url_for("view"))

@app.route("/decrypt/<int:key_id>")
@login_required
def decrypt(key_id):
    from modules.key_storage import get_key_by_id
    key_row = get_key_by_id(key_id)
    if not key_row:
        flash("Key not found.", "warning")
        return redirect(url_for("view"))
    try:
        decrypted = decrypt_data(key_row[2])
        flash(f"Decrypted Key #{key_id}: {decrypted}", "info")
    except Exception:
        flash("Failed to decrypt key. The master key may have changed.", "danger")
    return redirect(url_for("view"))

# ──────────────────────────────────────────────

if __name__ == "__main__":
    import threading
    import webbrowser

    def open_browser():
        webbrowser.open("http://127.0.0.1:5000")

    # Open browser after 1 second delay (gives Flask time to start)
    threading.Timer(1.0, open_browser).start()

    app.run(debug=False)
