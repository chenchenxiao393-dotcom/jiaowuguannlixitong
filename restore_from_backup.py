"""
从备份恢复数据
"""
import sqlite3
from app import app
from models import db, User, Course, CourseEnrollment
from datetime import datetime

# 连接到备份数据库
backup_db = sqlite3.connect('instance/database_backup_20251125_220931.db')
backup_cursor = backup_db.cursor()

with app.app_context():
    print("从备份恢复数据...")
    
    # 1. 恢复用户
    print("\n[1/3] 恢复用户...")
    backup_cursor.execute("SELECT * FROM user")
    users = backup_cursor.fetchall()
    
    for user_row in users:
        user = User(
            id=user_row[0],
            username=user_row[1],
            password_hash=user_row[2],
            role=user_row[3],
            status=user_row[4],
            real_name=user_row[5],
            email=user_row[6],
            phone=user_row[7],
            gender=user_row[8],
            student_id=user_row[9],
            major=user_row[10],
            class_name=user_row[11],
            enrollment_year=user_row[12],
            student_status=user_row[13],
            teacher_id=user_row[14],
            department=user_row[15],
            title=user_row[16],
            created_at=datetime.fromisoformat(user_row[17]) if user_row[17] else datetime.utcnow()
        )
        db.session.add(user)
    
    db.session.commit()
    print(f"✓ 恢复了 {len(users)} 个用户")
    
    # 2. 恢复课程
    print("\n[2/3] 恢复课程...")
    backup_cursor.execute("SELECT * FROM course")
    courses = backup_cursor.fetchall()
    
    admin = User.query.filter_by(role='admin').first()
    
    for course_row in courses:
        course = Course(
            id=course_row[0],
            course_code=course_row[1],
            course_name=course_row[2],
            teacher_id=course_row[3],
            credits=course_row[4],
            hours=course_row[5],
            semester=course_row[6],
            classroom=course_row[7],
            schedule=course_row[8],
            max_students=course_row[9],
            prerequisites=course_row[10],
            grade_requirement=course_row[11],
            major_requirement=course_row[12],
            description=course_row[13],
            syllabus=course_row[14],
            textbook=course_row[15],
            status='active',  # 原有课程默认已激活
            created_at=datetime.fromisoformat(course_row[17]) if course_row[17] else datetime.utcnow(),
            # 新字段
            course_type='elective',  # 默认选修
            created_by=course_row[3],  # 教师创建
            approved_by=admin.id if admin else None,
            approved_at=datetime.utcnow()
        )
        db.session.add(course)
    
    db.session.commit()
    print(f"✓ 恢复了 {len(courses)} 门课程")
    
    # 3. 恢复选课记录
    print("\n[3/3] 恢复选课记录...")
    backup_cursor.execute("SELECT * FROM course_student")
    enrollments = backup_cursor.fetchall()
    
    for enroll_row in enrollments:
        enrollment = CourseEnrollment(
            course_id=enroll_row[0],
            student_id=enroll_row[1],
            enrollment_date=datetime.fromisoformat(enroll_row[2]) if enroll_row[2] else datetime.utcnow(),
            enrollment_type='elective',  # 默认选修
            assigned_by=enroll_row[1],  # 学生自己选的
            grade=enroll_row[3],
            status=enroll_row[4] if enroll_row[4] else 'active'
        )
        db.session.add(enrollment)
    
    db.session.commit()
    print(f"✓ 恢复了 {len(enrollments)} 条选课记录")
    
    print("\n" + "="*60)
    print("✅ 数据恢复完成！")
    print("="*60)
    print(f"\n统计:")
    print(f"  用户: {User.query.count()}")
    print(f"  课程: {Course.query.count()}")
    print(f"  选课: {CourseEnrollment.query.count()}")

backup_db.close()
