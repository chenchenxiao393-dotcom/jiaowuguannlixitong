import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # 数据库配置 - 使用绝对路径确保数据持久化
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
    
    # 确保instance目录存在
    if not os.path.exists(INSTANCE_DIR):
        os.makedirs(INSTANCE_DIR)
    
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(INSTANCE_DIR, "course_system.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 系统参数
    COURSE_SELECTION_START = None
    COURSE_SELECTION_END = None
    GRADE_INPUT_START = None
    GRADE_INPUT_END = None
