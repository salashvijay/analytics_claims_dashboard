"""Configuration management for Analytics & Claims Dashboard."""

import os
import logging
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class FlaskConfig:
    """Flask configuration."""
    env: str = os.getenv('FLASK_ENV', 'development')
    debug: bool = os.getenv('FLASK_DEBUG', 'False') == 'True'
    host: str = os.getenv('FLASK_HOST', '0.0.0.0')
    port: int = int(os.getenv('FLASK_PORT', 5002))
    workers: int = int(os.getenv('FLASK_WORKERS', 4))
    secret_key: str = os.getenv('SECRET_KEY', 'dev-secret-key')


@dataclass
class DatabaseConfig:
    """Database configuration."""
    url: str = os.getenv('DATABASE_URL', 'sqlite:///dashboard.db')
    echo: bool = os.getenv('DATABASE_ECHO', 'False') == 'True'
    pool_size: int = int(os.getenv('DATABASE_POOL_SIZE', 20))
    max_overflow: int = int(os.getenv('DATABASE_MAX_OVERFLOW', 40))


@dataclass
class CacheConfig:
    """Cache configuration."""
    redis_url: str = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    ttl_seconds: int = int(os.getenv('CACHE_TTL', 3600))
    enable_cache: bool = os.getenv('ENABLE_CACHE', 'True') == 'True'


@dataclass
class APIConfig:
    """API configuration."""
    paginate_per_page: int = int(os.getenv('PAGINATE_PER_PAGE', 100))
    max_filters: int = int(os.getenv('MAX_FILTERS', 10))
    export_timeout_seconds: int = int(os.getenv('EXPORT_TIMEOUT', 300))


@dataclass
class DashboardConfig:
    """Dashboard configuration."""
    refresh_interval_ms: int = int(os.getenv('DASHBOARD_REFRESH', 30000))
    max_chart_points: int = int(os.getenv('MAX_CHART_POINTS', 500))
    enable_real_time: bool = os.getenv('ENABLE_REALTIME', 'True') == 'True'
    realtime_interval_ms: int = int(os.getenv('REALTIME_INTERVAL', 5000))


@dataclass
class ReportConfig:
    """Report generation configuration."""
    enable_reports: bool = os.getenv('ENABLE_REPORTS', 'True') == 'True'
    report_formats: list = ('pdf', 'csv', 'excel', 'json')
    reports_path: str = os.getenv('REPORTS_PATH', './reports')
    max_report_rows: int = int(os.getenv('MAX_REPORT_ROWS', 100000))


@dataclass
class LoggingConfig:
    """Logging configuration."""
    level: str = os.getenv('LOG_LEVEL', 'INFO')
    format: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    file_path: str = os.getenv('LOG_FILE_PATH', './logs/dashboard.log')
    max_bytes: int = int(os.getenv('LOG_MAX_BYTES', 10485760))
    backup_count: int = int(os.getenv('LOG_BACKUP_COUNT', 5))


@dataclass
class AppConfig:
    """Root application configuration."""
    flask: FlaskConfig = FlaskConfig()
    database: DatabaseConfig = DatabaseConfig()
    cache: CacheConfig = CacheConfig()
    api: APIConfig = APIConfig()
    dashboard: DashboardConfig = DashboardConfig()
    report: ReportConfig = ReportConfig()
    logging: LoggingConfig = LoggingConfig()

    def __post_init__(self):
        """Create necessary directories."""
        Path(self.report.reports_path).mkdir(parents=True, exist_ok=True)
        Path(self.logging.file_path).parent.mkdir(parents=True, exist_ok=True)


def setup_logging(config: AppConfig) -> logging.Logger:
    """Configure logging."""
    logger = logging.getLogger()
    logger.setLevel(config.logging.level)

    from logging.handlers import RotatingFileHandler
    file_handler = RotatingFileHandler(
        config.logging.file_path,
        maxBytes=config.logging.max_bytes,
        backupCount=config.logging.backup_count
    )
    file_handler.setLevel(config.logging.level)
    formatter = logging.Formatter(config.logging.format)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(config.logging.level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


# Global config instance
config = AppConfig()
logger = setup_logging(config)
