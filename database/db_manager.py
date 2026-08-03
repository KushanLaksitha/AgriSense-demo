"""
AgriSense - Database Manager (MySQL)
Handles engine creation, auto-creating the 'agrisense' database if it doesn't
exist yet, schema migrations, table setup, and provides a session factory.
"""

import pymysql
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_URL
from database.models import Base, Crop
from theme import SUPPORTED_VEGETABLES

engine = create_engine(DB_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def _ensure_database_exists():
    """Connects without selecting a DB and creates it if missing."""
    connection = pymysql.connect(
        host=DB_HOST,
        port=int(DB_PORT),
        user=DB_USER,
        password=DB_PASSWORD,
        charset="utf8mb4",
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        connection.commit()
    finally:
        connection.close()


def _migrate_schema():
    """Applies ALTER TABLE statements to sync existing database tables with new model columns."""
    try:
        with engine.connect() as conn:
            # Check users table columns
            cols_result = conn.execute(text("SHOW COLUMNS FROM users"))
            existing_cols = {row[0] for row in cols_result.fetchall()}

            if "activated_at" not in existing_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN activated_at DATETIME NULL"))
            if "failed_login_attempts" not in existing_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN failed_login_attempts INT NOT NULL DEFAULT 0"))
            if "lockout_until" not in existing_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN lockout_until DATETIME NULL"))

            conn.commit()
    except Exception as e:
        print(f"[DB Migration] Schema migration notice: {e}")


def init_db():
    """Create the database (if missing), all tables, migrate schema, and seed base crops."""
    _ensure_database_exists()
    Base.metadata.create_all(engine)
    _migrate_schema()
    seed_crops()


def seed_crops():
    session = SessionLocal()
    try:
        existing = {c.crop_name for c in session.query(Crop).all()}
        for veg in SUPPORTED_VEGETABLES:
            if veg not in existing:
                session.add(Crop(crop_name=veg, category="Vegetable"))
        session.commit()
    finally:
        session.close()


def get_session():
    """Use as: session = get_session() ... session.close()"""
    return SessionLocal()
