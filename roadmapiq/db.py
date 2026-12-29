"""Database schema and data access. Works on SQLite and PostgreSQL."""
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import (CheckConstraint, Column, Float, ForeignKey, Integer,
                        MetaData, String, Table, create_engine, event, func,
                        insert, select)

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"
metadata = MetaData()

objectives = Table(
    "objectives", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(200), nullable=False, unique=True),
    Column("weight", Float, CheckConstraint("weight > 0"), nullable=False),
)
features = Table(
    "features", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(200), nullable=False, unique=True),
    Column("description", String(1000), nullable=False, default=""),
    Column("effort_weeks", Float, CheckConstraint("effort_weeks > 0"), nullable=False),
)
okr_links = Table(
    "okr_links", metadata,
    Column("feature_id", ForeignKey("features.id"), primary_key=True),
    Column("objective_id", ForeignKey("objectives.id"), primary_key=True),
    Column("contribution", Integer, CheckConstraint("contribution BETWEEN 0 AND 3"), nullable=False),
)
feedback = Table(
    "feedback", metadata,
    Column("id", Integer, primary_key=True),
    Column("feature_id", ForeignKey("features.id"), nullable=False),
    Column("team", String(100), nullable=False),
    Column("rating", Integer, CheckConstraint("rating BETWEEN 1 AND 5"), nullable=False),
    Column("comment", String(1000), nullable=False, default=""),
)
market_signals = Table(
    "market_signals", metadata,
    Column("id", Integer, primary_key=True),
    Column("feature_id", ForeignKey("features.id"), nullable=False),
    Column("source", String(200), nullable=False),
    Column("strength", Integer, CheckConstraint("strength BETWEEN 1 AND 5"), nullable=False),
)


def get_engine(url=None):
    engine = create_engine(url or os.getenv("DATABASE_URL") or "sqlite:///roadmapiq.db")
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def _enforce_foreign_keys(conn, _):
            conn.execute("PRAGMA foreign_keys=ON")
    return engine


def init_db(engine, sample=True):
    """Create tables and, if the database is empty, load the sample data."""
    metadata.create_all(engine)
    with engine.begin() as conn:
        if not sample or conn.scalar(select(func.count()).select_from(features)):
            return
        ids = {}
        for table, key in ((objectives, "objective"), (features, "feature")):
            for row in _read(table.name):
                ids[key, row["name"]] = conn.execute(insert(table).values(**row)).inserted_primary_key[0]
        for table in (okr_links, feedback, market_signals):
            for row in _read(table.name):
                row["feature_id"] = ids["feature", row.pop("feature")]
                if "objective" in row:
                    row["objective_id"] = ids["objective", row.pop("objective")]
                conn.execute(insert(table).values(**row))


def _read(name):
    return pd.read_csv(SAMPLE_DIR / f"{name}.csv", keep_default_na=False).to_dict("records")


def load(engine):
    """Return every table as a DataFrame, keyed by table name."""
    with engine.connect() as conn:
        return {t.name: pd.read_sql(select(t), conn) for t in metadata.sorted_tables}


def add_feature(engine, name, description, effort_weeks, contributions):
    """contributions maps objective id to a 0-3 rating."""
    with engine.begin() as conn:
        fid = conn.execute(insert(features).values(
            name=name, description=description, effort_weeks=effort_weeks)).inserted_primary_key[0]
        for objective_id, value in contributions.items():
            if value:
                conn.execute(insert(okr_links).values(
                    feature_id=fid, objective_id=objective_id, contribution=value))
    return fid


def add_feedback(engine, feature_id, team, rating, comment):
    with engine.begin() as conn:
        conn.execute(insert(feedback).values(
            feature_id=feature_id, team=team, rating=rating, comment=comment))


def add_signal(engine, feature_id, source, strength):
    with engine.begin() as conn:
        conn.execute(insert(market_signals).values(
            feature_id=feature_id, source=source, strength=strength))
