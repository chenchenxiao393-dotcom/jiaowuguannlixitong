"""
测试批量导入用户功能
"""
import pandas as pd

# 创建测试数据
test_data = {
    '用户名': ['import_student1', 'import_student2', 'import_teacher1'],
    '密码': ['123456', '123456', '123456'],
    '角色': ['student', 'student', 'teacher'],
    '真实姓名': ['导入学生1', '导入学生2', '导入教师1'],
    '邮箱': ['student1@test.com', 'student2@test.com', 'teacher1@test.com'],
    '手机': ['13800000001', '13800000002', '13800000003'],
    '学号': ['2024101', '2024102', ''],
    '专业': ['软件工程', '计算机科学', ''],
    '班级': ['软件2401', '计科2401', '']
}

# 创建DataFrame
df = pd.DataFrame(test_data)

# 保存为Excel
filename = '批量导入测试数据.xlsx'
df.to_excel(filename, index=False, engine='openpyxl')

print(f'✓ 测试文件已创建: {filename}')
print(f'✓ 包含 {len(df)} 条用户数据')
print('\n数据预览:')
print(df.to_string(index=False))
print('\n请使用管理员账号登录系统，在"批量导入用户"页面上传此文件进行测试。')
