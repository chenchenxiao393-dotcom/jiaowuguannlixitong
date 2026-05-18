from app import app

with app.test_client() as client:
    # 登录
    client.post('/login', data={
        'username': 'admin',
        'password': 'admin123'
    })
    
    # 获取管理员主页
    response = client.get('/admin/dashboard')
    html = response.data.decode('utf-8')
    
    print("管理员主页内容检查:")
    print(f"  状态码: {response.status_code}")
    print(f"  包含'快速操作': {'快速操作' in html}")
    print(f"  包含'创建用户': {'创建用户' in html}")
    print(f"  包含'分配必修课程': {'分配必修课程' in html}")
    print(f"  包含'发布公告': {'发布公告' in html}")
    print(f"  包含'查看统计': {'查看统计' in html}")
    
    # 查找快速操作部分
    if '快速操作' in html:
        start = html.find('快速操作')
        section = html[start:start+500]
        print(f"\n快速操作部分预览:")
        print(section[:200])
