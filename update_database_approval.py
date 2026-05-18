"""
数据库更新脚本 - 添加注册审核功能
"""
from app import app
from models import db, SystemConfig

def update_database():
    """更新数据库，添加审核相关字段和配置"""
    with app.app_context():
        print('=' * 60)
        print('开始更新数据库...')
        print('=' * 60)
        
        try:
            # 创建所有表（包括新的SystemConfig表）
            db.create_all()
            print('✓ 数据库表已更新')
            
            # 添加审核字段到User表（如果不存在）
            with db.engine.connect() as conn:
                # 检查字段是否已存在
                result = conn.execute(db.text("PRAGMA table_info(user)"))
                columns = [row[1] for row in result.fetchall()]
                
                if 'approval_status' not in columns:
                    conn.execute(db.text("ALTER TABLE user ADD COLUMN approval_status VARCHAR(20) DEFAULT 'approved'"))
                    conn.commit()
                    print('✓ 添加字段: approval_status')
                
                if 'approved_by' not in columns:
                    conn.execute(db.text("ALTER TABLE user ADD COLUMN approved_by INTEGER"))
                    conn.commit()
                    print('✓ 添加字段: approved_by')
                
                if 'approved_at' not in columns:
                    conn.execute(db.text("ALTER TABLE user ADD COLUMN approved_at DATETIME"))
                    conn.commit()
                    print('✓ 添加字段: approved_at')
                
                if 'rejection_reason' not in columns:
                    conn.execute(db.text("ALTER TABLE user ADD COLUMN rejection_reason VARCHAR(200)"))
                    conn.commit()
                    print('✓ 添加字段: rejection_reason')
            
            # 初始化系统配置
            if not SystemConfig.query.filter_by(config_key='require_registration_approval').first():
                SystemConfig.set_config(
                    'require_registration_approval',
                    'false',
                    '是否需要审核新用户注册'
                )
                print('✓ 初始化系统配置: 注册审核默认关闭')
            
            print('\n' + '=' * 60)
            print('✅ 数据库更新完成！')
            print('=' * 60)
            print('\n新功能说明：')
            print('  1. 管理员可以在"系统设置"中开启/关闭注册审核')
            print('  2. 开启后，新用户注册需要管理员审核才能登录')
            print('  3. 管理员可以在"待审核用户"页面批准或拒绝申请')
            print('  4. 用户注册时可以填写更多信息（姓名、邮箱、电话）')
            print('\n访问路径：')
            print('  - 系统设置：/admin/system_settings')
            print('  - 待审核用户：/admin/pending_users')
            print('\n')
            
        except Exception as e:
            print(f'✗ 更新失败: {str(e)}')
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    update_database()
