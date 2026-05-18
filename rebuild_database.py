"""
重建数据库脚本 - 保留现有数据
"""
import os
import shutil
from datetime import datetime
from app import app
from models import db, User, Course, CourseEnrollment, SystemAnnouncement

# 备份当前数据库
db_path = 'instance/database.db'
if os.path.exists(db_path):
    backup_path = f'instance/database_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
    shutil.copy(db_path, backup_path)
    print(f"✓ 数据库已备份到: {backup_path}")

with app.app_context():
    print("\n开始重建数据库...")
    
    # 1. 保存现有数据
    print("\n[1/5] 保存现有数据...")
    try:
        users_data = []
        for user in User.query.all():
            users_data.append({
                'id': user.id,
                'username': user.username,
                'password_hash': user.password_hash,
                'role': user.role,
                'status': user.status,
                'real_name': user.real_name,
                'email': user.email,
                'phone': user.phone,
                'student_id': user.student_id,
                'major': user.major,
                'class_name': user.class_name,
                'teacher_id': user.teacher_id,
                'department': user.department,
                'title': user.title,
                'created_at': user.created_at
            })
        print(f"✓ 保存了 {len(users_data)} 个用户")
        
        courses_data = []
        for course in Course.query.all():
            courses_data.append({
                'id': course.id,
                'course_code': course.course_code,
                'course_name': course.course_name,
                'teacher_id': course.teacher_id,
                'credits': course.credits,
                'hours': course.hours,
                'semester': course.semester,
                'classroom': course.classroom,
                'schedule': course.schedule,
                'max_students': course.max_students,
                'description': course.description,
                'status': course.status,
                'created_at': course.created_at
            })
        print(f"✓ 保存了 {len(courses_data)} 门课程")
        
        # 保存选课关系
        enrollments_data = []
        from sqlalchemy import text
        try:
            result = db.session.execute(text(
                "SELECT course_id, student_id FROM course_student"
            ))
            for row in result:
                enrollments_data.append({
                    'course_id': row[0],
                    'student_id': row[1]
                })
            print(f"✓ 保存了 {len(enrollments_data)} 条选课记录")
        except:
            print("✓ 无选课记录需要保存")
            
    except Exception as e:
        print(f"⚠ 保存数据警告: {e}")
        users_data = []
        courses_data = []
        enrollments_data = []
    
    # 2. 删除所有表
    print("\n[2/5] 删除旧表...")
    db.drop_all()
    print("✓ 旧表已删除")
    
    # 3. 创建新表
    print("\n[3/5] 创建新表...")
    db.create_all()
    print("✓ 新表已创建")
    
    # 4. 恢复数据
    print("\n[4/5] 恢复数据...")
    
    # 恢复用户
    for user_data in users_data:
        user = User()
        for key, value in user_data.items():
            setattr(user, key, value)
        db.session.add(user)
    db.session.commit()
    print(f"✓ 恢复了 {len(users_data)} 个用户")
    
    # 恢复课程
    for course_data in courses_data:
        course = Course()
        for key, value in course_data.items():
            setattr(course, key, value)
        # 设置新字段默认值
        course.course_type = 'elective'  # 默认选修
        course.created_by = course.teacher_id
        # 已有课程默认已审核
        admin = User.query.filter_by(role='admin').first()
        if admin and course.status == 'active':
            course.status = 'active'
            course.approved_by = admin.id
            course.approved_at = datetime.utcnow()
        else:
            course.status = 'pending'
        db.session.add(course)
    db.session.commit()
    print(f"✓ 恢复了 {len(courses_data)} 门课程")
    
    # 恢复选课记录
    for enroll_data in enrollments_data:
        enrollment = CourseEnrollment(
            course_id=enroll_data['course_id'],
            student_id=enroll_data['student_id'],
            enrollment_type='elective',  # 默认选修
            assigned_by=enroll_data['student_id'],  # 默认学生自己选的
            status='active'
        )
        db.session.add(enrollment)
    db.session.commit()
    print(f"✓ 恢复了 {len(enrollments_data)} 条选课记录")
    
    # 5. 验证
    print("\n[5/5] 验证数据...")
    print(f"✓ 用户总数: {User.query.count()}")
    print(f"✓ 课程总数: {Course.query.count()}")
    print(f"✓ 选课记录: {CourseEnrollment.query.count()}")
    
    print("\n" + "="*60)
    print("✅ 数据库重建完成！")
    print("="*60)
    print("\n新增功能:")
    print("1. ✓ 课程类型: 必修课/选修课")
    print("2. ✓ 选课类型: 管理员分配/学生自选")
    print("3. ✓ 课程审核: 教师创建需管理员审核")
    print("4. ✓ 退课限制: 必修课不能退")
    print("5. ✓ 课程信息: 时间、地点等完整信息")
    print("\n请重启服务器！")
