#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
成绩管理系统测试脚本
"""

import os
import sys
from datetime import datetime
import random

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, User, Course, CourseEnrollment, Grade

def create_test_data():
    """创建测试数据"""
    with app.app_context():
        try:
            print("创建测试数据...")
            
            # 创建测试教师
            teacher = User.query.filter_by(username='teacher_test').first()
            if not teacher:
                teacher = User(
                    username='teacher_test',
                    role='teacher',
                    real_name='测试教师',
                    teacher_id='T001',
                    department='计算机学院'
                )
                teacher.set_password('123456')
                db.session.add(teacher)
                db.session.commit()
                print("✓ 创建测试教师")
            
            # 创建测试课程
            course = Course.query.filter_by(course_code='CS101').first()
            if not course:
                course = Course(
                    course_code='CS101',
                    course_name='数据结构与算法',
                    teacher_id=teacher.id,
                    credits=3.0,
                    hours=48,
                    semester='2024春季',
                    max_students=50,
                    status='active'
                )
                db.session.add(course)
                db.session.commit()
                print("✓ 创建测试课程")
            
            # 创建测试学生
            students = []
            for i in range(1, 21):  # 创建20个学生
                student_id = f'2024{i:03d}'
                student = User.query.filter_by(student_id=student_id).first()
                if not student:
                    student = User(
                        username=f'student_{i:03d}',
                        role='student',
                        real_name=f'学生{i:02d}',
                        student_id=student_id,
                        class_name='计算机2024-1班',
                        major='计算机科学与技术'
                    )
                    student.set_password('123456')
                    db.session.add(student)
                    students.append(student)
            
            if students:
                db.session.commit()
                print(f"✓ 创建 {len(students)} 个测试学生")
            
            # 创建选课记录
            all_students = User.query.filter_by(role='student').filter(
                User.student_id.like('2024%')
            ).all()
            
            enrolled_count = 0
            for student in all_students:
                enrollment = CourseEnrollment.query.filter_by(
                    course_id=course.id,
                    student_id=student.id
                ).first()
                
                if not enrollment:
                    enrollment = CourseEnrollment(
                        course_id=course.id,
                        student_id=student.id,
                        enrollment_type='required',
                        assigned_by=teacher.id,
                        status='active'
                    )
                    db.session.add(enrollment)
                    enrolled_count += 1
            
            if enrolled_count > 0:
                db.session.commit()
                print(f"✓ 创建 {enrolled_count} 条选课记录")
            
            return course.id, teacher.id
            
        except Exception as e:
            print(f"✗ 创建测试数据失败: {str(e)}")
            db.session.rollback()
            return None, None

def test_grade_operations(course_id, teacher_id):
    """测试成绩操作"""
    with app.app_context():
        try:
            print("\n测试成绩管理功能...")
            
            # 获取选课学生
            enrollments = CourseEnrollment.query.filter_by(
                course_id=course_id, 
                status='active'
            ).all()
            
            if not enrollments:
                print("✗ 没有找到选课学生")
                return False
            
            # 1. 测试成绩录入
            print("1. 测试成绩录入...")
            grade_count = 0
            for enrollment in enrollments:
                # 随机生成成绩
                score = round(random.uniform(60, 100), 1)
                
                grade = Grade(
                    course_id=course_id,
                    student_id=enrollment.student_id,
                    score=score,
                    grade_type='final',
                    entered_by=teacher_id,
                    note=f'期末考试成绩'
                )
                db.session.add(grade)
                grade_count += 1
            
            db.session.commit()
            print(f"✓ 录入 {grade_count} 条成绩")
            
            # 2. 测试排名更新
            print("2. 测试排名更新...")
            Grade.update_rankings(course_id, 'final')
            print("✓ 排名更新完成")
            
            # 3. 测试归并排序
            print("3. 测试归并排序...")
            grades = Grade.query.filter_by(course_id=course_id, grade_type='final').all()
            sorted_grades = Grade.merge_sort_grades(grades)
            
            # 验证排序结果
            is_sorted = True
            for i in range(1, len(sorted_grades)):
                if sorted_grades[i-1].score < sorted_grades[i].score:
                    is_sorted = False
                    break
            
            if is_sorted:
                print("✓ 归并排序测试通过")
            else:
                print("✗ 归并排序测试失败")
                return False
            
            # 4. 显示成绩统计
            print("4. 成绩统计:")
            scores = [g.score for g in grades]
            print(f"   - 总人数: {len(scores)}")
            print(f"   - 最高分: {max(scores)}")
            print(f"   - 最低分: {min(scores)}")
            print(f"   - 平均分: {sum(scores)/len(scores):.1f}")
            
            # 显示前5名
            print("   - 前5名:")
            top_grades = db.session.query(Grade, User).join(
                User, Grade.student_id == User.id
            ).filter(
                Grade.course_id == course_id,
                Grade.grade_type == 'final'
            ).order_by(Grade.rank.asc()).limit(5).all()
            
            for grade, student in top_grades:
                print(f"     {grade.rank}. {student.real_name} ({student.student_id}): {grade.score}分")
            
            return True
            
        except Exception as e:
            print(f"✗ 成绩操作测试失败: {str(e)}")
            db.session.rollback()
            return False

def test_batch_operations(course_id, teacher_id):
    """测试批量操作"""
    with app.app_context():
        try:
            print("\n测试批量操作...")
            
            # 1. 测试批量更新成绩
            print("1. 测试批量更新成绩...")
            grades = Grade.query.filter_by(course_id=course_id, grade_type='final').all()
            
            update_count = 0
            for grade in grades[:5]:  # 更新前5个学生的成绩
                grade.score = min(100, grade.score + random.uniform(1, 5))
                update_count += 1
            
            db.session.commit()
            Grade.update_rankings(course_id, 'final')
            print(f"✓ 批量更新 {update_count} 条成绩")
            
            # 2. 测试添加期中成绩
            print("2. 测试添加期中成绩...")
            enrollments = CourseEnrollment.query.filter_by(
                course_id=course_id, 
                status='active'
            ).all()
            
            midterm_count = 0
            for enrollment in enrollments[:10]:  # 为前10个学生添加期中成绩
                midterm_grade = Grade(
                    course_id=course_id,
                    student_id=enrollment.student_id,
                    score=round(random.uniform(70, 95), 1),
                    grade_type='midterm',
                    entered_by=teacher_id,
                    note='期中考试成绩'
                )
                db.session.add(midterm_grade)
                midterm_count += 1
            
            db.session.commit()
            Grade.update_rankings(course_id, 'midterm')
            print(f"✓ 添加 {midterm_count} 条期中成绩")
            
            return True
            
        except Exception as e:
            print(f"✗ 批量操作测试失败: {str(e)}")
            db.session.rollback()
            return False

def display_grade_summary():
    """显示成绩汇总"""
    with app.app_context():
        try:
            print("\n成绩系统汇总:")
            
            # 统计各类成绩数量
            final_count = Grade.query.filter_by(grade_type='final').count()
            midterm_count = Grade.query.filter_by(grade_type='midterm').count()
            quiz_count = Grade.query.filter_by(grade_type='quiz').count()
            assignment_count = Grade.query.filter_by(grade_type='assignment').count()
            
            print(f"✓ 期末成绩: {final_count} 条")
            print(f"✓ 期中成绩: {midterm_count} 条")
            print(f"✓ 小测成绩: {quiz_count} 条")
            print(f"✓ 作业成绩: {assignment_count} 条")
            print(f"✓ 总计: {final_count + midterm_count + quiz_count + assignment_count} 条")
            
        except Exception as e:
            print(f"✗ 显示汇总失败: {str(e)}")

def main():
    """主函数"""
    print("=" * 50)
    print("成绩管理系统测试")
    print("=" * 50)
    
    # 创建测试数据
    course_id, teacher_id = create_test_data()
    if not course_id or not teacher_id:
        print("✗ 测试数据创建失败")
        return
    
    # 测试成绩操作
    if not test_grade_operations(course_id, teacher_id):
        print("✗ 成绩操作测试失败")
        return
    
    # 测试批量操作
    if not test_batch_operations(course_id, teacher_id):
        print("✗ 批量操作测试失败")
        return
    
    # 显示汇总
    display_grade_summary()
    
    print("\n" + "=" * 50)
    print("✓ 所有测试通过！成绩管理系统功能正常")
    print("=" * 50)

if __name__ == '__main__':
    main()