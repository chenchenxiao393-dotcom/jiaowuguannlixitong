"""
数据库检查脚本 - 检查数据库状态和位置
"""
from app import app
from models import db, User
import os

def check_database():
    """检查数据库状态"""
    with app.app_context():
        print('=' * 60)
        print('数据库检查')
        print('=' * 60)
        
        # 显示数据库配置
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        print(f'\n数据库URI: {db_uri}')
        
        # 提取数据库文件路径
        if db_uri.startswith('sqlite:///'):
            db_path = db_uri.replace('sqlite:///', '')
            db_path = os.path.abspath(db_path)
            print(f'数据库文件路径: {db_path}')
            
            # 检查文件是否存在
            if os.path.exists(db_path):
                file_size = os.path.getsize(db_path)
                print(f'数据库文件大小: {file_size / 1024:.2f} KB')
                print('✓ 数据库文件存在')
            else:
                print('✗ 数据库文件不存在')
                return
        
        # 检查表是否存在
        try:
            user_count = User.query.count()
            print(f'\n用户总数: {user_count}')
            
            # 显示所有用户
            if user_count > 0:
                print('\n用户列表:')
                users = User.query.all()
                for user in users:
                    status_text = '✓' if user.status == 'active' else '✗'
                    approval_text = user.approval_status
                    print(f'  {status_text} {user.username} ({user.role}) - {user.real_name or "未设置"} - 审核:{approval_text}')
            else:
                print('\n⚠️  数据库中没有用户')
        except Exception as e:
            print(f'\n✗ 查询失败: {str(e)}')
        
        print('\n' + '=' * 60)

if __name__ == '__main__':
    check_database()
