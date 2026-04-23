import os
import sys
import logging
from typing import Optional
from datetime import datetime
from logging.handlers import RotatingFileHandler


class DynamicFilter(logging.Filter):
    def filter(self, record):
        from app.core.setting_manager import is_log_info_enabled, is_log_request_enabled
        
        if hasattr(record, 'is_request_log') and record.is_request_log:
            return is_log_request_enabled()
        
        if record.levelno >= logging.ERROR:
            return True
        
        return is_log_info_enabled()


def setup_logger(
    name: str = "furryhome",
    log_level: int = logging.INFO,
    log_dir: str = "logs"
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    logger.propagate = False
    
    if logger.handlers:
        logger.handlers.clear()
    
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)
    console_handler.addFilter(DynamicFilter())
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
    info_handler.addFilter(DynamicFilter())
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
    request_handler.addFilter(DynamicFilter())
    
    request_logger = logging.getLogger(f"{name}.request")
    request_logger.setLevel(logging.INFO)
    request_logger.propagate = True
    if request_logger.handlers:
        request_logger.handlers.clear()
    request_logger.addHandler(request_handler)
    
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
    from app.core.setting_manager import is_log_request_enabled
    
    if not is_log_request_enabled():
        return
    
    request_logger = logging.getLogger("furryhome.request")
    user_info = f"user={user_id}" if user_id else "user=guest"
    
    extra = {'is_request_log': True}
    
    request_logger.info(
        f"{client_ip or '-'} | {method} {path} | status={status_code} | duration={duration:.3f}s | {user_info}",
        extra=extra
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
    from app.core.setting_manager import is_log_info_enabled
    
    if not is_log_info_enabled():
        return
    
    perf_msg = f"PERFORMANCE: {operation} took {duration:.3f}s"
    if details:
        perf_msg += f" | details={details}"
    logger.info(perf_msg)


def log_info(message: str):
    from app.core.setting_manager import is_log_info_enabled
    
    if not is_log_info_enabled():
        return
    logger.info(message)


def log_debug(message: str):
    from app.core.setting_manager import is_log_info_enabled
    
    if not is_log_info_enabled():
        return
    logger.debug(message)


def log_warning(message: str):
    logger.warning(message)
