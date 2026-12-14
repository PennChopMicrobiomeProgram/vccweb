import os
import uuid
from vccweb.sampledata import SampleData
from flask import (
    Blueprint,
    current_app,
    Flask,
    redirect,
    render_template,
    request,
    session,
    url_for,
)


vcc = Blueprint("vcc", __name__)

database_uri = os.getenv("DATABASE_URL", "/var/www/flask-production/vccweb-main/data/samples.csv")

@vcc.before_request
def require_login():
    # If already authenticated, continue
    if session.get("authenticated"):
        print("I am authentic!")
        return

    # Endpoint unknown for static files and bad requests
    if request.endpoint is None:
        return

    # Endpoints allowed without auth
    exempt_endpoints = {"vcc.login", "static"}
    if request.endpoint in exempt_endpoints:
        return

    # Prevent redirect loop: don't redirect /login?next=/login
    if request.path.startswith(url_for("vcc.login")):
        return

    # Redirect to login page with original path as `next`
    return redirect(url_for("vcc.login", next=request.path))


@vcc.route("/login", methods=["GET", "POST"])
def login():
    error = None
    next_url = request.args.get("next") or url_for("vcc.samples")

    if request.method == "POST":
        print(request.form.get("password"))
        if request.form.get("password") == current_app.config["SHARED_PASSWORD"]:
            session["authenticated"] = True
            print("Next URL printout:", next_url)
            return redirect(next_url)
        error = "Incorrect password"

    return render_template("login.html", error=error)


@vcc.route("/logout")
def logout():
    session.pop("authenticated", None)
    return redirect(url_for("vcc.login"))


@vcc.route("/")
def samples():
    data = current_app.config["DATA"]
    return render_template("samples.html", data=data)

@vcc.route("/validate")
def validate():
    data = current_app.config["DATA"]
    results = data.check()
    return render_template("validation.html", results=results)

def create_app(input_data, shared_password):
    app = Flask(__name__, static_url_path="/static")
    app.secret_key = uuid.uuid4().hex
    
    app.config["SHARED_PASSWORD"] = shared_password
    app.config["SESSION_COOKIE_PATH"] = "/"
    app.config["DATA"] = input_data

    app.register_blueprint(vcc)

    return app

def init_app(input_fp, shared_password):
    with open(input_fp) as f:
        data = SampleData.from_csv(f)
    
    app = create_app(data, shared_password)

    return app
