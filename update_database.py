"""
数据库更新脚本
将旧的 course_student 表数据迁移到新的 CourseEnrollment 模型
"""
from app import app
from models import db, User, Course, CourseEnrollment
from sqlalchemy import text

with app.app_context():
    print("开始数据库更新...")
    
    # 1. 创建新表
    print("\n[1/4] 创建新表...")
    db.create_all()
    print("✓ 新表创建完成")
    
    # 2. 迁移旧数据（如果存在）
    print("\n[2/4] 迁移旧数据...")
    try:
        # 检查旧表是否存在
        result = db.session.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='course_student'"
        ))
        if result.fetchone():
            # 迁移数据
            old_data = db.session.execute(text(
                "SELECT course_id, student_id, enrollment_date, grade, status FROM course_student"
            )).fetchall()
            
            for row in old_data:
                # 检查是否已存在
                existing = CourseEnrollment.query.filter_by(
                    course_id=row[0],
                    student_id=row[1]
                ).first()
                
                if not existing:
                    enrollment = CourseEnrollment(
                        course_id=row[0],
                        student_id=row[1],
                        enrollment_date=row[2],
                        enrollment_type='elective',  # 默认为选修
                        assigned_by=row[1],  # 默认为学生自己选的
                        grade=row[3],
                        status=row[4] or 'active'
                    )
                    db.session.add(enrollment)
            
            db.session.commit()
            print(f"✓ 迁移了 {len(old_data)} 条选课记录")
        else:
            print("✓ 无需迁移（旧表不存在）")
    except Exception as e:
        print(f"⚠ 迁移警告: {e}")
        db.session.rollback()
    
    # 3. 更新课程表字段
    print("\n[3/4] 更新课程表...")
    try:
        # 为现有课程添加默认值
        courses = Course.query.all()
        for course in courses:
            if not hasattr(course, 'course_type') or course.course_type is None:
                course.course_type = 'elective'
            if not hasattr(course, 'created_by') or course.created_by is None:
                # 默认设置为课程教师创建
                course.created_by = course.teacher_id
            if course.status == 'active' and not hasattr(course, 'approved_by'):
                # 已激活的课程默认已审核
                admin = User.query.filter_by(role='admin').first()
                if admin:
                    course.approved_by = admin.id
        
        db.session.commit()
        print(f"✓ 更新了 {len(courses)} 门课程")
    except Exception as e:
        print(f"⚠ 更新警告: {e}")
        db.session.rollback()
    
    # 4. 验证数据
    print("\n[4/4] 验证数据...")
    total_courses = Course.query.count()
    total_enrollments = CourseEnrollment.query.count()
    total_students = User.query.filter_by(role='student').count()
    
    print(f"✓ 课程总数: {total_courses}")
    print(f"✓ 选课记录: {total_enrollments}")
    print(f"✓ 学生总数: {total_students}")
    
    print("\n" + "="*50)
    print("✅ 数据库更新完成！")
    print("="*50)
    print("\n新功能说明:")
    print("1. 课程分为必修课和选修课")
    print("2. 选课记录包含分配类型（必修/选修）")
    print("3. 必修课由管理员分配，学生不能退课")
    print("4. 选修课学生可以自由选退")
    print("5. 教师创建的课程需要管理员审核")
    print("\n请重启服务器以应用更改。")
