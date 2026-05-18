from app import app
from models import db, User

with app.app_context():
    # 获取所有学生
    students = User.query.filter_by(role='student').all()
    print(f"\n找到 {len(students)} 个学生:")
    for s in students:
        print(f"  ID: {s.id}, 用户名: {s.username}, 姓名: {s.real_name or '未设置'}")
    
    # 测试路由
    print("\n测试分配课程路由:")
    with app.test_client() as client:
        # 先登录
        response = client.post('/login', data={
            'username': 'admin',
            'password': 'admin123'
        }, follow_redirects=False)
        print(f"  登录状态: {response.status_code}")
        
        # 访问用户管理页面
        response = client.get('/admin/users?role=student')
        print(f"  用户管理页面: {response.status_code}")
        if response.status_code == 200:
            if '分配课程' in response.data.decode('utf-8'):
                print("  ✓ 页面包含'分配课程'按钮")
            else:
                print("  ✗ 页面不包含'分配课程'按钮")
        
        # 测试分配课程页面
        if students:
            student_id = students[0].id
            response = client.get(f'/admin/student/{student_id}/assign_courses')
            print(f"  分配课程页面 (学生ID {student_id}): {response.status_code}")
            if response.status_code == 200:
                print("  ✓ 分配课程页面可以访问")
            else:
                print(f"  ✗ 分配课程页面访问失败: {response.status_code}")

print("\n测试完成！")
