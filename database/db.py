
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from core.config import DATABASE_PATH, DATABASE_URL


# --------------------------------------------------
# DATABASE DIRECTORY
# --------------------------------------------------

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# DATABASE ENGINE
# --------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)


# --------------------------------------------------
# SESSION MANAGEMENT
# --------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# --------------------------------------------------
# DECLARATIVE BASE
# --------------------------------------------------

Base = declarative_base()


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------


def initialize_database() -> None:
    """
    Creates all registered database tables.
    """

    import database.models

    Base.metadata.create_all(bind=engine)



# --------------------------------------------------
# DATABASE SESSION
# --------------------------------------------------

def get_db():
    """
    Provides a database session.

    Usage:
        db = get_db()
        try:
            ...
        finally:
            db.close()
    """

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# --------------------------------------------------
# DATABASE HEALTH CHECK
# --------------------------------------------------

def check_database_connection() -> bool:
    """
    Checks whether the SQLite database is accessible.
    """

    from sqlalchemy import text

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return True

    except Exception as error:
        print(f"Database connection error: {error}")
        return False
