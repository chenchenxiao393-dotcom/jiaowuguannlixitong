"""
数据库备份和恢复脚本
"""
import os
import shutil
from datetime import datetime
from app import app

def backup_database():
    """备份数据库"""
    with app.app_context():
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        
        if db_uri.startswith('sqlite:///'):
            db_path = db_uri.replace('sqlite:///', '')
            db_path = os.path.abspath(db_path)
            
            if not os.path.exists(db_path):
                print('✗ 数据库文件不存在，无法备份')
                return False
            
            # 创建备份目录
            backup_dir = os.path.join(os.path.dirname(db_path), 'backups')
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            # 生成备份文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_file = os.path.join(backup_dir, f'course_system_{timestamp}.db')
            
            # 复制数据库文件
            shutil.copy2(db_path, backup_file)
            
            file_size = os.path.getsize(backup_file)
            print(f'✓ 数据库已备份到: {backup_file}')
            print(f'  文件大小: {file_size / 1024:.2f} KB')
            return True
        else:
            print('✗ 不支持的数据库类型')
            return False

def restore_database(backup_file):
    """恢复数据库"""
    with app.app_context():
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        
        if not os.path.exists(backup_file):
            print(f'✗ 备份文件不存在: {backup_file}')
            return False
        
        if db_uri.startswith('sqlite:///'):
            db_path = db_uri.replace('sqlite:///', '')
            db_path = os.path.abspath(db_path)
            
            # 备份当前数据库（如果存在）
            if os.path.exists(db_path):
                current_backup = db_path + '.before_restore'
                shutil.copy2(db_path, current_backup)
                print(f'✓ 当前数据库已备份到: {current_backup}')
            
            # 恢复数据库
            shutil.copy2(backup_file, db_path)
            print(f'✓ 数据库已从备份恢复: {backup_file}')
            return True
        else:
            print('✗ 不支持的数据库类型')
            return False

def list_backups():
    """列出所有备份"""
    with app.app_context():
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        
        if db_uri.startswith('sqlite:///'):
            db_path = db_uri.replace('sqlite:///', '')
            db_path = os.path.abspath(db_path)
            backup_dir = os.path.join(os.path.dirname(db_path), 'backups')
            
            if not os.path.exists(backup_dir):
                print('✗ 备份目录不存在')
                return []
            
            backups = []
            for file in os.listdir(backup_dir):
                if file.endswith('.db'):
                    file_path = os.path.join(backup_dir, file)
                    file_size = os.path.getsize(file_path)
                    file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                    backups.append({
                        'file': file,
                        'path': file_path,
                        'size': file_size,
                        'time': file_time
                    })
            
            backups.sort(key=lambda x: x['time'], reverse=True)
            
            if backups:
                print('\n可用的备份文件:')
                for i, backup in enumerate(backups, 1):
                    print(f'{i}. {backup["file"]}')
                    print(f'   时间: {backup["time"].strftime("%Y-%m-%d %H:%M:%S")}')
                    print(f'   大小: {backup["size"] / 1024:.2f} KB')
            else:
                print('✗ 没有找到备份文件')
            
            return backups

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print('使用方法:')
        print('  备份: python backup_and_restore.py backup')
        print('  列出备份: python backup_and_restore.py list')
        print('  恢复: python backup_and_restore.py restore <备份文件路径>')
    elif sys.argv[1] == 'backup':
        backup_database()
    elif sys.argv[1] == 'list':
        list_backups()
    elif sys.argv[1] == 'restore' and len(sys.argv) > 2:
        restore_database(sys.argv[2])
    else:
        print('✗ 无效的命令')
