import os
import sys
import logging
from typing import Optional
from datetime import datetime
from logging.handlers import RotatingFileHandler

from app.core.setting_manager import is_log_info_enabled, is_log_request_enabled


def setup_logger(
    name: str = "furryhome",
    log_level: int = logging.INFO,
    log_dir: str = "logs"
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    logger.propagate = False
    
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)
    logger.addHandler(console_handler)
    
    info_file = os.path.join(log_dir, "info.log")
    info_handler = RotatingFileHandler(
        info_file,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    info_handler.setFormatter(formatter)
    info_handler.setLevel(logging.INFO)
    logger.addHandler(info_handler)
    
    error_file = os.path.join(log_dir, "error.log")
    error_handler = RotatingFileHandler(
        error_file,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)
    logger.addHandler(error_handler)
    
    request_file = os.path.join(log_dir, "request.log")
    request_handler = RotatingFileHandler(
        request_file,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    request_handler.setFormatter(formatter)
    request_handler.setLevel(logging.INFO)
    request_logger = logging.getLogger(f"{name}.request")
    request_logger.setLevel(logging.INFO)
    request_logger.addHandler(request_handler)
    request_logger.propagate = True
    
    return logger


logger = setup_logger()


def log_request(
    method: str,
    path: str,
    status_code: int,
    duration: float,
    user_id: Optional[int] = None,
    client_ip: Optional[str] = None
):
    if not is_log_request_enabled():
        return
    
    request_logger = logging.getLogger("furryhome.request")
    user_info = f"user={user_id}" if user_id else "user=guest"
    request_logger.info(
        f"{client_ip or '-'} | {method} {path} | status={status_code} | duration={duration:.3f}s | {user_info}"
    )


def log_error(
    message: str,
    exception: Optional[Exception] = None,
    path: Optional[str] = None,
    method: Optional[str] = None
):
    error_info = []
    if path:
        error_info.append(f"path={path}")
    if method:
        error_info.append(f"method={method}")
    
    error_msg = f"{message}"
    if error_info:
        error_msg += f" ({', '.join(error_info)})"
    
    if exception:
        logger.error(error_msg, exc_info=exception)
    else:
        logger.error(error_msg)


def log_performance(
    operation: str,
    duration: float,
    details: Optional[dict] = None
):
    if not is_log_info_enabled():
        return
    
    perf_msg = f"PERFORMANCE: {operation} took {duration:.3f}s"
    if details:
        perf_msg += f" | details={details}"
    logger.info(perf_msg)


def log_info(message: str):
    if not is_log_info_enabled():
        return
    logger.info(message)


def log_debug(message: str):
    logger.debug(message)


def log_warning(message: str):
    logger.warning(message)
