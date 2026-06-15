from alembic.config import Config
from alembic import command
from pathlib import Path


def run_migrations(service_dir: str | Path):
    """Run alembic migrations to head"""
    service_dir = Path(service_dir)
    alembic_cfg = Config(str(service_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(service_dir / "migrations"))
    command.upgrade(alembic_cfg, "head")