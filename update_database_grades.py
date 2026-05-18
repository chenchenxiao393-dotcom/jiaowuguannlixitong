#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库更新脚本 - 添加成绩管理表
"""

import os
import sys
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, Grade, User, Course, CourseEnrollment

def update_database():
    """更新数据库结构"""
    with app.app_context():
        try:
            print("开始更新数据库...")
            
            # 创建新表
            db.create_all()
            print("✓ 数据库表结构已更新")
            
            # 迁移现有成绩数据
            migrate_existing_grades()
            
            print("✓ 数据库更新完成")
            
        except Exception as e:
            print(f"✗ 数据库更新失败: {str(e)}")
            return False
    
    return True

def migrate_existing_grades():
    """迁移CourseEnrollment表中的现有成绩到Grade表"""
    try:
        # 查找所有有成绩的选课记录
        enrollments_with_grades = CourseEnrollment.query.filter(
            CourseEnrollment.grade.isnot(None)
        ).all()
        
        migrated_count = 0
        
        for enrollment in enrollments_with_grades:
            # 检查是否已经迁移过
            existing_grade = Grade.query.filter_by(
                course_id=enrollment.course_id,
                student_id=enrollment.student_id,
                grade_type='final'
            ).first()
            
            if not existing_grade:
                # 创建新的成绩记录
                grade = Grade(
                    course_id=enrollment.course_id,
                    student_id=enrollment.student_id,
                    score=enrollment.grade,
                    grade_type='final',
                    entered_by=enrollment.course.teacher_id or 1,  # 如果没有教师，使用管理员ID
                    entered_at=enrollment.enrollment_date or datetime.utcnow()
                )
                db.session.add(grade)
                migrated_count += 1
        
        if migrated_count > 0:
            db.session.commit()
            print(f"✓ 已迁移 {migrated_count} 条现有成绩记录")
            
            # 更新所有课程的排名
            courses_with_grades = db.session.query(Grade.course_id).distinct().all()
            for (course_id,) in courses_with_grades:
                Grade.update_rankings(course_id, 'final')
            
            print("✓ 已更新所有课程排名")
        else:
            print("✓ 没有需要迁移的成绩数据")
            
    except Exception as e:
        print(f"✗ 成绩数据迁移失败: {str(e)}")
        db.session.rollback()
        raise

def check_database():
    """检查数据库状态"""
    with app.app_context():
        try:
            # 检查Grade表是否存在
            from sqlalchemy import text
            result = db.session.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='grade'"))
            grade_table_exists = result.fetchone() is not None
            
            if grade_table_exists:
                grade_count = Grade.query.count()
                print(f"✓ Grade表已存在，包含 {grade_count} 条记录")
            else:
                print("✗ Grade表不存在")
            
            # 检查其他表
            user_count = User.query.count()
            course_count = Course.query.count()
            enrollment_count = CourseEnrollment.query.count()
            
            print(f"✓ 数据库统计:")
            print(f"  - 用户: {user_count}")
            print(f"  - 课程: {course_count}")
            print(f"  - 选课记录: {enrollment_count}")
            if grade_table_exists:
                print(f"  - 成绩记录: {grade_count}")
            
        except Exception as e:
            print(f"✗ 数据库检查失败: {str(e)}")

def main():
    """主函数"""
    print("=" * 50)
    print("成绩管理系统 - 数据库更新工具")
    print("=" * 50)
    
    # 检查当前数据库状态
    print("\n1. 检查当前数据库状态:")
    check_database()
    
    # 自动执行更新
    print("\n2. 准备更新数据库...")
    print("自动执行更新...")
    
    if True:
        print("\n3. 开始更新数据库:")
        if update_database():
            print("\n4. 更新后数据库状态:")
            check_database()
            print("\n✓ 数据库更新成功！")
        else:
            print("\n✗ 数据库更新失败！")
            sys.exit(1)
    else:
        print("\n取消更新操作")

if __name__ == '__main__':
    main()