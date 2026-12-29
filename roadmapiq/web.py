"""Flask routes."""
from flask import Flask, Response, abort, redirect, render_template, request, url_for
from sqlalchemy.exc import IntegrityError

from . import db, scoring
from .report import to_markdown


def _number(source, name, default=None, low=0, high=1000, kind=float):
    raw = source.get(name, default)
    try:
        value = kind(raw)
    except (TypeError, ValueError):
        abort(400, f"{name} must be a number.")
    if not low <= value <= high:
        abort(400, f"{name} must be between {low} and {high}.")
    return value


def _text(name, limit, required=True):
    value = request.form.get(name, "").strip()
    if (required and not value) or len(value) > limit:
        abort(400, f"{name} is required and must be at most {limit} characters.")
    return value


def create_app(database_url=None, sample=True):
    app = Flask(__name__)
    engine = db.get_engine(database_url)
    db.init_db(engine, sample)

    def current():
        weights = {k: _number(request.args, k, v * 100, high=100)
                   for k, v in scoring.DEFAULT_WEIGHTS.items()}
        capacity = _number(request.args, "capacity", 12, low=1)
        try:
            roadmap = scoring.build_roadmap(db.load(engine), weights, capacity)
        except ValueError as err:
            abort(400, str(err))
        return roadmap, weights, capacity

    @app.before_request
    def same_origin_only():
        origin = request.headers.get("Origin")
        if request.method == "POST" and origin and origin != request.host_url.rstrip("/"):
            abort(403)

    @app.errorhandler(400)
    def bad_request(err):
        return render_template("error.html", message=err.description), 400

    @app.get("/")
    def index():
        roadmap, weights, capacity = current()
        return render_template("index.html", rows=roadmap.reset_index().to_dict("records"),
                               weights=weights, capacity=capacity, labels=scoring.LABELS)

    @app.get("/report.md")
    def report():
        return Response(to_markdown(*current()), mimetype="text/markdown")

    @app.get("/roadmap.csv")
    def export():
        return Response(current()[0].to_csv(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=roadmap.csv"})

    @app.route("/features/new", methods=["GET", "POST"])
    def new_feature():
        goals = db.load(engine)["objectives"].to_dict("records")
        if request.method == "GET":
            return render_template("new.html", objectives=goals)
        links = {g["id"]: _number(request.form, f"okr_{g['id']}", 0, high=3, kind=int) for g in goals}
        try:
            fid = db.add_feature(engine, _text("name", 200), _text("description", 1000, False),
                                 _number(request.form, "effort_weeks", low=0.5, high=200), links)
        except IntegrityError:
            abort(400, "A feature with that name already exists.")
        return redirect(url_for("feature", fid=fid))

    @app.get("/features/<int:fid>")
    def feature(fid):
        roadmap, _, _ = current()
        if fid not in roadmap.index:
            abort(404)
        data = db.load(engine)

        def pick(name):
            return data[name][data[name]["feature_id"] == fid].to_dict("records")

        return render_template("feature.html", fid=fid, f=roadmap.loc[fid], labels=scoring.LABELS,
                               feedback=pick("feedback"), signals=pick("market_signals"))

    def save(action):
        try:
            action()
        except IntegrityError:
            abort(404)

    @app.post("/features/<int:fid>/feedback")
    def post_feedback(fid):
        args = (_text("team", 100), _number(request.form, "rating", low=1, high=5, kind=int),
                _text("comment", 1000, False))
        save(lambda: db.add_feedback(engine, fid, *args))
        return redirect(url_for("feature", fid=fid))

    @app.post("/features/<int:fid>/signals")
    def post_signal(fid):
        args = (_text("source", 200), _number(request.form, "strength", low=1, high=5, kind=int))
        save(lambda: db.add_signal(engine, fid, *args))
        return redirect(url_for("feature", fid=fid))

    return app
