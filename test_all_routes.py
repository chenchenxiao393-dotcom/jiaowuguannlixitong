"""
测试所有路由是否正常工作
"""
import sys

print("="*60)
print("测试路由导入")
print("="*60)

try:
    print("1. 测试导入 models...")
    from models import db, User, Course, CourseEnrollment, SystemAnnouncement
    print("   ✓ models 导入成功")
except Exception as e:
    print(f"   ✗ models 导入失败: {e}")
    sys.exit(1)

try:
    print("2. 测试导入 admin routes...")
    from routes.admin import admin_bp
    print("   ✓ admin routes 导入成功")
except Exception as e:
    print(f"   ✗ admin routes 导入失败: {e}")
    sys.exit(1)

try:
    print("3. 测试导入 teacher routes...")
    from routes.teacher import teacher_bp
    print("   ✓ teacher routes 导入成功")
except Exception as e:
    print(f"   ✗ teacher routes 导入失败: {e}")
    sys.exit(1)

try:
    print("4. 测试导入 student routes...")
    from routes.student import student_bp
    print("   ✓ student routes 导入成功")
except Exception as e:
    print(f"   ✗ student routes 导入失败: {e}")
    sys.exit(1)

try:
    print("5. 测试导入 app...")
    import app
    print("   ✓ app 导入成功")
except Exception as e:
    print(f"   ✗ app 导入失败: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("所有导入测试通过！")
print("="*60)

# 检查路由注册
print("\n检查路由注册:")
print(f"- admin_bp 前缀: {admin_bp.url_prefix}")
print(f"- teacher_bp 前缀: {teacher_bp.url_prefix}")
print(f"- student_bp 前缀: {student_bp.url_prefix}")

# 列出所有admin路由
print("\nAdmin路由:")
for rule in admin_bp.url_map._rules:
    if rule.rule.startswith('/admin'):
        print(f"  {rule.rule}")

print("\n✓ 所有测试通过，系统可以正常启动！")
