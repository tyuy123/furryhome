import random
import re
from typing import Optional

from app.core.cache import cache_manager
from app.core.logger import log_info, log_warning

VERIFY_CODE_KEY_PREFIX = "furryhome:sms:code:"
VERIFY_CODE_TTL = 300
VERIFY_CODE_SEND_COOLDOWN = 60

UNIVERSAL_VERIFY_CODE = "111111"


def generate_verify_code() -> str:
    return "".join([str(random.randint(0, 9)) for _ in range(6)])


def is_valid_phone(phone: str) -> bool:
    if not phone:
        return False
    pattern = r"^1[3-9]\d{9}$"
    return bool(re.match(pattern, phone))


def get_code_key(phone: str, purpose: str = "register") -> str:
    return f"{VERIFY_CODE_KEY_PREFIX}{purpose}:{phone}"


def get_cooldown_key(phone: str) -> str:
    return f"{VERIFY_CODE_KEY_PREFIX}cooldown:{phone}"


def can_send_code(phone: str) -> bool:
    if cache_manager.is_enabled:
        cooldown_key = get_cooldown_key(phone)
        if cache_manager.get(cooldown_key):
            return False
    return True


def get_cooldown_remaining(phone: str) -> int:
    if not cache_manager.is_enabled:
        return 0
    cooldown_key = get_cooldown_key(phone)
    return cache_manager.get(cooldown_key) or 0


def send_verify_code(phone: str, purpose: str = "register") -> tuple[bool, str]:
    if not is_valid_phone(phone):
        return False, "请输入正确的11位手机号码"
    
    if not can_send_code(phone):
        remaining = get_cooldown_remaining(phone)
        return False, f"验证码发送太频繁，请在 {remaining} 秒后再试"
    
    code = generate_verify_code()
    
    log_info(f"[SMS] 发送验证码到 {phone}, 验证码: {code}, 用途: {purpose}")
    print(f"=== 验证码 {phone}: {code} （万能验证码：{UNIVERSAL_VERIFY_CODE}）===")
    
    code_key = get_code_key(phone, purpose)
    if cache_manager.is_enabled:
        cache_manager.set(code_key, code, VERIFY_CODE_TTL)
        cache_manager.set(get_cooldown_key(phone), VERIFY_CODE_SEND_COOLDOWN, VERIFY_CODE_SEND_COOLDOWN)
    
    return True, "验证码发送成功"


def verify_code(phone: str, code: str, purpose: str = "register") -> tuple[bool, str]:
    if not is_valid_phone(phone):
        return False, "请输入正确的11位手机号码"
    
    if not code or len(code) != 6:
        return False, "请输入6位验证码"
    
    if code == UNIVERSAL_VERIFY_CODE:
        log_info(f"[SMS] 使用万能验证码验证通过: {phone}")
        return True, "验证通过"
    
    code_key = get_code_key(phone, purpose)
    if not cache_manager.is_enabled:
        log_warning("[SMS] Redis 未启用，验证码验证跳过（仅开发环境）")
        return True, "验证通过（Redis 未启用）"
    
    stored_code = cache_manager.get(code_key)
    if not stored_code:
        return False, "验证码已过期或不存在"
    
    if str(stored_code) != code:
        return False, "验证码错误"
    
    return True, "验证通过"


def clear_verify_code(phone: str, purpose: str = "register"):
    code_key = get_code_key(phone, purpose)
    if cache_manager.is_enabled:
        cache_manager.delete(code_key)
