"""
生产环境配置文件
"""
import os

class ProductionConfig:
    """生产环境配置"""
    
    # 安全密钥（请修改为随机字符串）
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-very-secret-key-change-this-in-production'
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = 'sqlite:///instance/course_system.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 文件上传配置
    UPLOAD_FOLDER = 'static/avatars'
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB
    
    # 会话配置
    PERMANENT_SESSION_LIFETIME = 3600  # 1小时
    SESSION_COOKIE_SECURE = True  # HTTPS环境下启用
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # 调试模式（生产环境必须关闭）
    DEBUG = False
    TESTING = False
    
    # 服务器配置
    HOST = '0.0.0.0'
    PORT = 5000
