#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DOCTORA Security Module
نظام الحماية الأمنية المتقدم
المطور: @tt66_t
"""

import hashlib
import secrets
import time
import re
from functools import wraps
from flask import request, jsonify, session
from datetime import datetime, timedelta

# ============== إعدادات الحماية ==============

class SecurityConfig:
    """إعدادات الحماية"""
    # Rate Limiting
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_TIME = 300  # 5 دقائق
    MAX_REQUESTS_PER_MINUTE = 60
    
    # Password Policy
    MIN_PASSWORD_LENGTH = 8
    REQUIRE_UPPERCASE = True
    REQUIRE_LOWERCASE = True
    REQUIRE_NUMBERS = True
    REQUIRE_SPECIAL_CHARS = False
    
    # Session Security
    SESSION_TIMEOUT = 3600  # ساعة واحدة
    REQUIRE_HTTPS = False  # تفعيل في الإنتاج
    
    # Input Validation
    MAX_USERNAME_LENGTH = 50
    MAX_PASSWORD_LENGTH = 128
    ALLOWED_USERNAME_CHARS = re.compile(r'^[a-zA-Z0-9_\-\.]+$')

# ============== Rate Limiting ==============

class RateLimiter:
    """نظام تحديد معدل الطلبات"""
    def __init__(self):
        self.requests = {}  # {ip: [(timestamp, endpoint)]}
        self.login_attempts = {}  # {ip: [(timestamp, success)]}
        self.cleanup_interval = 300  # 5 دقائق
        self.last_cleanup = time.time()
    
    def cleanup_old_entries(self):
        """تنظيف السجلات القديمة"""
        now = time.time()
        if now - self.last_cleanup < self.cleanup_interval:
            return
        
        # تنظيف الطلبات القديمة
        for ip in list(self.requests.keys()):
            self.requests[ip] = [
                (ts, ep) for ts, ep in self.requests[ip]
                if now - ts < 60
            ]
            if not self.requests[ip]:
                del self.requests[ip]
        
        # تنظيف محاولات تسجيل الدخول القديمة
        for ip in list(self.login_attempts.keys()):
            self.login_attempts[ip] = [
                (ts, success) for ts, success in self.login_attempts[ip]
                if now - ts < SecurityConfig.LOCKOUT_TIME
            ]
            if not self.login_attempts[ip]:
                del self.login_attempts[ip]
        
        self.last_cleanup = now
    
    def check_rate_limit(self, ip, endpoint='/'):
        """فحص معدل الطلبات"""
        self.cleanup_old_entries()
        now = time.time()
        
        if ip not in self.requests:
            self.requests[ip] = []
        
        # إضافة الطلب الحالي
        self.requests[ip].append((now, endpoint))
        
        # حساب عدد الطلبات في الدقيقة الأخيرة
        recent_requests = [
            ts for ts, ep in self.requests[ip]
            if now - ts < 60
        ]
        
        return len(recent_requests) <= SecurityConfig.MAX_REQUESTS_PER_MINUTE
    
    def check_login_attempts(self, ip):
        """فحص محاولات تسجيل الدخول"""
        self.cleanup_old_entries()
        now = time.time()
        
        if ip not in self.login_attempts:
            return True
        
        # حساب المحاولات الفاشلة في الفترة الأخيرة
        failed_attempts = [
            ts for ts, success in self.login_attempts[ip]
            if now - ts < SecurityConfig.LOCKOUT_TIME and not success
        ]
        
        return len(failed_attempts) < SecurityConfig.MAX_LOGIN_ATTEMPTS
    
    def record_login_attempt(self, ip, success):
        """تسجيل محاولة تسجيل دخول"""
        if ip not in self.login_attempts:
            self.login_attempts[ip] = []
        
        self.login_attempts[ip].append((time.time(), success))
    
    def get_remaining_lockout_time(self, ip):
        """الحصول على الوقت المتبقي للحظر"""
        if ip not in self.login_attempts:
            return 0
        
        now = time.time()
        failed_attempts = [
            ts for ts, success in self.login_attempts[ip]
            if now - ts < SecurityConfig.LOCKOUT_TIME and not success
        ]
        
        if len(failed_attempts) < SecurityConfig.MAX_LOGIN_ATTEMPTS:
            return 0
        
        oldest_attempt = min(failed_attempts)
        elapsed = now - oldest_attempt
        return max(0, SecurityConfig.LOCKOUT_TIME - elapsed)

# إنشاء instance عام
rate_limiter = RateLimiter()

# ============== Input Validation ==============

class InputValidator:
    """نظام التحقق من المدخلات"""
    
    @staticmethod
    def validate_username(username):
        """التحقق من اسم المستخدم"""
        if not username:
            return False, "اسم المستخدم مطلوب"
        
        if len(username) < 3:
            return False, "اسم المستخدم يجب أن يكون 3 أحرف على الأقل"
        
        if len(username) > SecurityConfig.MAX_USERNAME_LENGTH:
            return False, f"اسم المستخدم يجب ألا يتجاوز {SecurityConfig.MAX_USERNAME_LENGTH} حرفاً"
        
        if not SecurityConfig.ALLOWED_USERNAME_CHARS.match(username):
            return False, "اسم المستخدم يحتوي على أحرف غير مسموح بها"
        
        return True, "OK"
    
    @staticmethod
    def validate_password(password):
        """التحقق من كلمة المرور"""
        if not password:
            return False, "كلمة المرور مطلوبة"
        
        if len(password) < SecurityConfig.MIN_PASSWORD_LENGTH:
            return False, f"كلمة المرور يجب أن تكون {SecurityConfig.MIN_PASSWORD_LENGTH} أحرف على الأقل"
        
        if len(password) > SecurityConfig.MAX_PASSWORD_LENGTH:
            return False, f"كلمة المرور يجب ألا تتجاوز {SecurityConfig.MAX_PASSWORD_LENGTH} حرفاً"
        
        if SecurityConfig.REQUIRE_UPPERCASE and not any(c.isupper() for c in password):
            return False, "كلمة المرور يجب أن تحتوي على حرف كبير واحد على الأقل"
        
        if SecurityConfig.REQUIRE_LOWERCASE and not any(c.islower() for c in password):
            return False, "كلمة المرور يجب أن تحتوي على حرف صغير واحد على الأقل"
        
        if SecurityConfig.REQUIRE_NUMBERS and not any(c.isdigit() for c in password):
            return False, "كلمة المرور يجب أن تحتوي على رقم واحد على الأقل"
        
        if SecurityConfig.REQUIRE_SPECIAL_CHARS and not any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password):
            return False, "كلمة المرور يجب أن تحتوي على رمز خاص واحد على الأقل"
        
        return True, "OK"
    
    @staticmethod
    def sanitize_input(text):
        """تنظيف المدخلات من المحتوى الخطر"""
        if not text:
            return ""
        
        # إزالة الأحرف الخطرة
        dangerous_chars = ['<', '>', '"', "'", '&', '\\', '/', '\x00']
        for char in dangerous_chars:
            text = text.replace(char, '')
        
        return text.strip()
    
    @staticmethod
    def validate_path(path):
        """التحقق من المسار لمنع Path Traversal"""
        if not path:
            return False, "المسار مطلوب"
        
        # منع استخدام .. و ~ و /
        dangerous_patterns = ['..', '~', '//', '\\\\', '\x00']
        for pattern in dangerous_patterns:
            if pattern in path:
                return False, "المسار يحتوي على أحرف غير مسموح بها"
        
        # منع المسارات المطلقة
        if path.startswith('/') or path.startswith('\\'):
            return False, "المسارات المطلقة غير مسموح بها"
        
        # منع أسماء الملفات الخطرة
        dangerous_files = ['passwd', 'shadow', 'hosts', '.env', '.git']
        for dangerous in dangerous_files:
            if dangerous in path.lower():
                return False, "اسم الملف غير مسموح به"
        
        return True, "OK"

# ============== CSRF Protection ==============

def generate_csrf_token():
    """إنشاء رمز CSRF"""
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(32)
    return session['csrf_token']

def validate_csrf_token(token):
    """التحقق من رمز CSRF"""
    return token and session.get('csrf_token') == token

# ============== Decorators ==============

def require_auth(f):
    """ديكوراتور يتطلب المصادقة"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return jsonify({'success': False, 'message': 'غير مصرح'}), 401
        return f(*args, **kwargs)
    return decorated_function

def require_admin(f):
    """ديكوراتور يتطلب صلاحيات المدير"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return jsonify({'success': False, 'message': 'غير مصرح'}), 401
        
        # فحص صلاحيات المدير (يجب تنفيذه في التطبيق الرئيسي)
        # هنا نفترض وجود دالة is_admin
        from bot_updated import is_admin
        if not is_admin(session['username']):
            return jsonify({'success': False, 'message': 'غير مصرح'}), 403
        
        return f(*args, **kwargs)
    return decorated_function

def rate_limit(f):
    """ديكوراتور لتحديد معدل الطلبات"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        ip = request.remote_addr
        
        if not rate_limiter.check_rate_limit(ip, request.endpoint):
            return jsonify({
                'success': False,
                'message': 'تم تجاوز الحد الأقصى للطلبات. الرجاء المحاولة لاحقاً'
            }), 429
        
        return f(*args, **kwargs)
    return decorated_function

def check_csrf(f):
    """ديكوراتور للتحقق من CSRF"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if request.method in ['POST', 'PUT', 'DELETE']:
            token = request.headers.get('X-CSRF-Token') or request.form.get('csrf_token')
            if not validate_csrf_token(token):
                return jsonify({
                    'success': False,
                    'message': 'رمز الأمان غير صحيح'
                }), 403
        return f(*args, **kwargs)
    return decorated_function

# ============== Password Hashing ==============

def hash_password(password, salt=None):
    """تشفير كلمة المرور مع Salt"""
    if salt is None:
        salt = secrets.token_hex(32)
    
    # استخدام PBKDF2 مع SHA-256
    hashed = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000  # عدد التكرارات
    ).hex()
    
    return f"{salt}${hashed}"

def verify_password(password, hashed_password):
    """التحقق من كلمة المرور"""
    try:
        salt, stored_hash = hashed_password.split('$')
        new_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        ).hex()
        return new_hash == stored_hash
    except:
        # للتوافق مع النظام القديم
        old_hash = hashlib.sha256(password.encode()).hexdigest()
        return old_hash == hashed_password

# ============== Security Headers ==============

def add_security_headers(response):
    """إضافة headers أمنية للاستجابة"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com"
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
    
    return response

# ============== IP Whitelist/Blacklist ==============

class IPFilter:
    """نظام تصفية عناوين IP"""
    def __init__(self):
        self.blacklist = set()
        self.whitelist = set()
    
    def add_to_blacklist(self, ip):
        """إضافة IP للقائمة السوداء"""
        self.blacklist.add(ip)
    
    def add_to_whitelist(self, ip):
        """إضافة IP للقائمة البيضاء"""
        self.whitelist.add(ip)
    
    def is_blocked(self, ip):
        """فحص إذا كان IP محظوراً"""
        if self.whitelist and ip not in self.whitelist:
            return True
        return ip in self.blacklist

ip_filter = IPFilter()

# ============== Logging ==============

class SecurityLogger:
    """نظام تسجيل الأحداث الأمنية"""
    def __init__(self):
        self.log_file = 'security.log'
    
    def log_event(self, event_type, details):
        """تسجيل حدث أمني"""
        timestamp = datetime.now().isoformat()
        ip = request.remote_addr if request else 'N/A'
        user = session.get('username', 'anonymous') if session else 'anonymous'
        
        log_entry = f"[{timestamp}] [{event_type}] [IP: {ip}] [User: {user}] {details}\n"
        
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
        except Exception as e:
            print(f"Failed to write security log: {e}")
    
    def log_login_attempt(self, username, success, ip):
        """تسجيل محاولة تسجيل دخول"""
        status = "SUCCESS" if success else "FAILED"
        self.log_event('LOGIN', f"{status} - Username: {username} - IP: {ip}")
    
    def log_suspicious_activity(self, activity_type, details):
        """تسجيل نشاط مشبوه"""
        self.log_event('SUSPICIOUS', f"{activity_type} - {details}")

security_logger = SecurityLogger()

# ============== تصدير الوحدات ==============

__all__ = [
    'SecurityConfig',
    'RateLimiter',
    'InputValidator',
    'rate_limiter',
    'generate_csrf_token',
    'validate_csrf_token',
    'require_auth',
    'require_admin',
    'rate_limit',
    'check_csrf',
    'hash_password',
    'verify_password',
    'add_security_headers',
    'IPFilter',
    'ip_filter',
    'SecurityLogger',
    'security_logger'
]

print("✅ DOCTORA Security Module loaded - Developed by @tt66_t")
