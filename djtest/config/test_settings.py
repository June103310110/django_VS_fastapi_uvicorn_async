"""
Django 測試設定
"""
from .settings import *

# 測試環境設定
TESTING = True

# 允許測試伺服器
ALLOWED_HOSTS = ['testserver', 'localhost', '127.0.0.1', '::1']

# 使用記憶體資料庫進行測試
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# 關閉記錄以加快測試速度
LOGGING_CONFIG = None

# 簡化密碼驗證
AUTH_PASSWORD_VALIDATORS = []

# 關閉快取
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
    }
}

# 關閉 CSRF 保護（僅用於測試）
MIDDLEWARE = [m for m in MIDDLEWARE if 'csrf' not in m.lower()]