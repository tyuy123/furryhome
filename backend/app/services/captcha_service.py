import random
import string
import base64
import io
import secrets
from typing import Tuple, Optional
from datetime import datetime, timedelta

from app.core.cache import cache_manager
from app.core.logger import log_info, log_debug, log_warning

CAPTCHA_KEY_PREFIX = "furryhome:captcha:"
CAPTCHA_TTL = 300
CAPTCHA_LENGTH = 4

CAPTCHA_CHARS = string.ascii_uppercase.replace('O', '').replace('I', '') + \
                 string.digits.replace('0', '').replace('1', '')


class CaptchaService:
    def generate_captcha_id(self) -> str:
        return secrets.token_urlsafe(32)

    def generate_captcha_code(self, length: int = CAPTCHA_LENGTH) -> str:
        return ''.join(random.choice(CAPTCHA_CHARS) for _ in range(length))

    def generate_svg_captcha(self, code: str, width: int = 150, height: int = 50) -> str:
        colors = [
            '#5c3a21', '#8b7355', '#d2691e', '#87ceeb', 
            '#4682b4', '#ff6b6b', '#6b8e23', '#8b4513'
        ]
        
        char_colors = random.sample(colors, min(len(code), len(colors)))
        if len(char_colors) < len(code):
            char_colors += random.choices(colors, k=len(code) - len(char_colors))
        
        noise_lines = ""
        for _ in range(6):
            x1 = random.randint(0, width)
            y1 = random.randint(0, height)
            x2 = random.randint(0, width)
            y2 = random.randint(0, height)
            color = random.choice(colors)
            noise_lines += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1" opacity="0.3"/>'
        
        noise_dots = ""
        for _ in range(20):
            cx = random.randint(0, width)
            cy = random.randint(0, height)
            r = random.randint(1, 2)
            color = random.choice(colors)
            noise_dots += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" opacity="0.4"/>'
        
        text_elements = ""
        char_width = width / (len(code) + 1)
        
        for i, char in enumerate(code):
            x = char_width * (i + 0.8)
            y = height * 0.65 + random.uniform(-8, 8)
            rotation = random.uniform(-15, 15)
            color = char_colors[i]
            font_size = int(height * 0.55)
            
            text_elements += f'''<text x="{x}" y="{y}" 
                fill="{color}" 
                font-size="{font_size}" 
                font-family="Arial, sans-serif" 
                font-weight="bold"
                text-anchor="middle"
                transform="rotate({rotation}, {x}, {y})">
                {char}
            </text>'''
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
        <svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
            <rect x="0" y="0" width="{width}" height="{height}" fill="#f5f5f5" rx="6"/>
            {noise_lines}
            {noise_dots}
            {text_elements}
        </svg>'''
        
        return svg

    def svg_to_base64(self, svg: str) -> str:
        svg_bytes = svg.encode('utf-8')
        base64_bytes = base64.b64encode(svg_bytes)
        base64_string = base64_bytes.decode('utf-8')
        return f"data:image/svg+xml;base64,{base64_string}"

    def generate_captcha(self) -> Tuple[str, str, str]:
        captcha_id = self.generate_captcha_id()
        code = self.generate_captcha_code()
        svg = self.generate_svg_captcha(code)
        image_data = self.svg_to_base64(svg)
        
        return captcha_id, code, image_data

    def get_captcha_key(self, captcha_id: str) -> str:
        return f"{CAPTCHA_KEY_PREFIX}{captcha_id}"

    def create_captcha(self, purpose: str = "login") -> Tuple[str, str]:
        captcha_id, code, image_data = self.generate_captcha()
        
        log_info(f"[Captcha] 生成验证码: id={captcha_id[:16]}..., code={code}, purpose={purpose}")
        
        if cache_manager.is_enabled:
            key = self.get_captcha_key(captcha_id)
            log_debug(f"[Captcha] 存储到 Redis: key={key}, code={code}")
            cache_manager.set(key, code, CAPTCHA_TTL)
        else:
            log_warning("[Captcha] Redis 未启用，验证码存储可能不可靠")
        
        return captcha_id, image_data

    def verify_captcha(self, captcha_id: str, user_code: str) -> Tuple[bool, str]:
        if not captcha_id:
            return False, "验证码ID缺失"
        
        if not user_code:
            return False, "请输入验证码"
        
        user_code_upper = user_code.strip().upper()
        
        if not cache_manager.is_enabled:
            log_warning("[Captcha] Redis 未启用，验证码验证跳过（仅开发环境）")
            return True, "验证通过（开发模式）"
        
        key = self.get_captcha_key(captcha_id)
        stored_code = cache_manager.get(key)
        
        if not stored_code:
            log_debug(f"[Captcha] 验证码不存在或已过期: key={key}")
            return False, "验证码已过期或不存在"
        
        stored_code_str = stored_code.decode('utf-8') if isinstance(stored_code, bytes) else str(stored_code)
        
        log_debug(f"[Captcha] 验证: user_code={user_code_upper}, stored_code={stored_code_str}")
        
        if stored_code_str.upper() != user_code_upper:
            return False, "验证码错误"
        
        cache_manager.delete(key)
        
        return True, "验证通过"

    def clear_captcha(self, captcha_id: str):
        key = self.get_captcha_key(captcha_id)
        if cache_manager.is_enabled:
            cache_manager.delete(key)


captcha_service = CaptchaService()
