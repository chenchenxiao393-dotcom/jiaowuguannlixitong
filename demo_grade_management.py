#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
成绩管理系统演示脚本
"""

import os
import sys
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, User, Course, Grade

def demo_grade_management():
    """演示成绩管理功能"""
    with app.app_context():
        print("=" * 60)
        print("成绩管理系统功能演示")
        print("=" * 60)
        
        # 1. 显示课程信息
        print("\n1. 课程信息:")
        courses = Course.query.all()
        for course in courses:
            print(f"   - {course.course_code}: {course.course_name}")
            if course.teacher:
                print(f"     教师: {course.teacher.real_name}")
        
        # 2. 显示成绩统计
        print("\n2. 成绩统计:")
        total_grades = Grade.query.count()
        print(f"   - 总成绩记录: {total_grades}")
        
        grade_types = ['final', 'midterm', 'quiz', 'assignment']
        type_names = {'final': '期末', 'midterm': '期中', 'quiz': '小测', 'assignment': '作业'}
        
        for grade_type in grade_types:
            count = Grade.query.filter_by(grade_type=grade_type).count()
            if count > 0:
                print(f"   - {type_names[grade_type]}成绩: {count} 条")
        
        # 3. 显示各课程成绩情况
        print("\n3. 各课程成绩情况:")
        for course in courses:
            grades = Grade.query.filter_by(course_id=course.id, grade_type='final').all()
            if grades:
                scores = [g.score for g in grades]
                avg_score = sum(scores) / len(scores)
                max_score = max(scores)
                min_score = min(scores)
                
                print(f"\n   {course.course_name}:")
                print(f"     - 学生人数: {len(grades)}")
                print(f"     - 平均分: {avg_score:.1f}")
                print(f"     - 最高分: {max_score}")
                print(f"     - 最低分: {min_score}")
                
                # 显示前3名
                top_grades = Grade.query.filter_by(
                    course_id=course.id, 
                    grade_type='final'
                ).order_by(Grade.rank.asc()).limit(3).all()
                
                print("     - 前3名:")
                for grade in top_grades:
                    student = User.query.get(grade.student_id)
                    print(f"       {grade.rank}. {student.real_name}: {grade.score}分")
        
        # 4. 演示归并排序功能
        print("\n4. 归并排序演示:")
        if courses:
            course = courses[0]
            grades = Grade.query.filter_by(course_id=course.id, grade_type='final').all()
            if grades:
                print(f"   对 {course.course_name} 的 {len(grades)} 条成绩进行排序...")
                
                # 打乱顺序
                import random
                random.shuffle(grades)
                print("   排序前（随机顺序）:")
                for i, grade in enumerate(grades[:5]):
                    student = User.query.get(grade.student_id)
                    print(f"     {student.real_name}: {grade.score}分")
                
                # 使用归并排序
                sorted_grades = Grade.merge_sort_grades(grades)
                print("   排序后（按分数降序）:")
                for i, grade in enumerate(sorted_grades[:5]):
                    student = User.query.get(grade.student_id)
                    print(f"     {i+1}. {student.real_name}: {grade.score}分")
        
        # 5. 功能特性说明
        print("\n5. 系统功能特性:")
        features = [
            "✓ 支持0-100分数值输入，自动校验有效性",
            "✓ 防止重复录入，自动更新现有成绩",
            "✓ 支持CSV/Excel格式批量导入",
            "✓ 采用归并排序算法，确保排名稳定性",
            "✓ 同分学生排名一致，录入后自动更新",
            "✓ 支持Excel/CSV格式导出",
            "✓ 包含学号、姓名、成绩、排名完整信息",
            "✓ 支持期末、期中、小测、作业多种成绩类型"
        ]
        
        for feature in features:
            print(f"   {feature}")
        
        # 6. 使用说明
        print("\n6. 使用说明:")
        print("   教师登录后，进入课程管理 → 选择课程 → 点击成绩按钮")
        print("   即可进入成绩管理界面，支持以下操作：")
        print("   - 单个录入：点击学生行的编辑按钮")
        print("   - 批量录入：使用批量录入页面")
        print("   - 文件导入：下载模板 → 填写成绩 → 上传文件")
        print("   - 成绩导出：选择Excel或CSV格式导出")
        
        print("\n" + "=" * 60)
        print("演示完成！成绩管理系统已准备就绪")
        print("=" * 60)

if __name__ == '__main__':
    demo_grade_management()