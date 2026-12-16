"""SQLite engine and explicit ORM transaction boundaries."""
from contextlib import contextmanager
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session


def make_engine(database):
    from sqlalchemy.engine import URL
    engine = create_engine(URL.create("sqlite", database=str(database)), hide_parameters=True,
                           connect_args={"timeout": 10})
    @event.listens_for(engine, "connect")
    def configure(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
    return engine


def initialise_engine(app):
    app.extensions["resourcehub_engine"] = make_engine(app.config["DATABASE"])


def get_db():
    from flask import current_app, g, has_request_context, request
    if "db" not in g:
        g.db = Session(current_app.extensions["resourcehub_engine"], expire_on_commit=False)
        if has_request_context() and request.method in {"GET", "HEAD"}:
            begin_read_snapshot(g.db)
    return g.db


def close_db(error=None):
    from flask import g
    db = g.pop("db", None)
    if db is not None:
        db.close()


def begin_read_snapshot(db):
    """Use one SQLite snapshot for identity, resource, and grant reads.

    Safe read requests only; write routes use a separate fresh write session.
    SQLite legacy mode does not automatically begin a transaction for SELECT.
    """
    if db.in_transaction():
        raise RuntimeError("A fresh session is required for a read snapshot")
    db.connection().exec_driver_sql("BEGIN")


@contextmanager
def write_transaction(db):
    """Acquire SQLite's write reservation before re-reading mutable state.

    Write routes use a fresh session, recheck current authority,
    then modify records under this transaction. Keep write operations short.
    """
    if db.in_transaction():
        raise RuntimeError("A fresh session is required for a write transaction")
    try:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
