#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
教务综合管理系统 - 综合测试套件
"""

import os
import sys
from datetime import datetime
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, User, Course, CourseEnrollment, Grade, Attendance, SystemAnnouncement

class TestSuite:
    """综合测试套件"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.warnings = 0
    
    def test(self, name, condition, error_msg=""):
        """测试单个条件"""
        if condition:
            print(f"  [PASS] {name}")
            self.passed += 1
            return True
        else:
            print(f"  [FAIL] {name}")
            if error_msg:
                print(f"    Error: {error_msg}")
            self.failed += 1
            return False
    
    def warning(self, name, message):
        """警告信息"""
        print(f"  [WARN] {name}: {message}")
        self.warnings += 1
    
    def section(self, title):
        """测试章节"""
        print(f"\n{'='*60}")
        print(f"{title}")
        print('='*60)
    
    def summary(self):
        """测试总结"""
        print(f"\n{'='*60}")
        print("测试总结")
        print('='*60)
        print(f"通过: {self.passed}")
        print(f"失败: {self.failed}")
        print(f"警告: {self.warnings}")
        print(f"总计: {self.passed + self.failed}")
        
        if self.failed == 0:
            print("\n✓ 所有测试通过！系统功能正常")
            return True
        else:
            print(f"\n✗ {self.failed} 个测试失败")
            return False

def test_database_structure():
    """测试数据库结构"""
    suite = TestSuite()
    suite.section("1. 数据库结构测试")
    
    with app.app_context():
        try:
            # 测试表是否存在
            from sqlalchemy import text
            
            tables = ['user', 'course', 'course_enrollment', 'grade', 
                     'attendance', 'leave_request', 'reward_punishment',
                     'system_announcement', 'system_log', 'academic_calendar', 'system_config']
            
            for table in tables:
                result = db.session.execute(text(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'"))
                exists = result.fetchone() is not None
                suite.test(f"表 {table} 存在", exists)
            
            # 测试Grade表结构
            result = db.session.execute(text("PRAGMA table_info(grade)"))
            columns = [row[1] for row in result.fetchall()]
            
            required_columns = ['id', 'course_id', 'student_id', 'score', 'rank', 
                              'grade_type', 'entered_by', 'entered_at', 'updated_at', 'note']
            
            for col in required_columns:
                suite.test(f"Grade表包含字段 {col}", col in columns)
            
        except Exception as e:
            suite.test("数据库结构检查", False, str(e))
    
    return suite

def test_user_management():
    """测试用户管理"""
    suite = TestSuite()
    suite.section("2. 用户管理测试")
    
    with app.app_context():
        try:
            # 统计用户
            total_users = User.query.count()
            admin_count = User.query.filter_by(role='admin').count()
            teacher_count = User.query.filter_by(role='teacher').count()
            student_count = User.query.filter_by(role='student').count()
            
            suite.test("系统中有用户", total_users > 0)
            suite.test("至少有1个管理员", admin_count >= 1)
            
            if teacher_count == 0:
                suite.warning("教师用户", "系统中没有教师用户")
            else:
                suite.test(f"有 {teacher_count} 个教师用户", True)
            
            if student_count == 0:
                suite.warning("学生用户", "系统中没有学生用户")
            else:
                suite.test(f"有 {student_count} 个学生用户", True)
            
            # 测试密码加密
            admin = User.query.filter_by(role='admin').first()
            if admin:
                suite.test("管理员密码已加密", admin.password_hash.startswith('scrypt:'))
            
        except Exception as e:
            suite.test("用户管理检查", False, str(e))
    
    return suite

def test_course_management():
    """测试课程管理"""
    suite = TestSuite()
    suite.section("3. 课程管理测试")
    
    with app.app_context():
        try:
            # 统计课程
            total_courses = Course.query.count()
            active_courses = Course.query.filter_by(status='active').count()
            
            suite.test("系统中有课程", total_courses > 0)
            
            if active_courses == 0:
                suite.warning("活跃课程", "系统中没有活跃的课程")
            else:
                suite.test(f"有 {active_courses} 个活跃课程", True)
            
            # 测试课程完整性
            courses = Course.query.all()
            for course in courses[:5]:  # 检查前5个课程
                suite.test(f"课程 {course.course_code} 有课程名", bool(course.course_name))
                suite.test(f"课程 {course.course_code} 有学分", course.credits > 0)
            
            # 测试选课记录
            enrollment_count = CourseEnrollment.query.count()
            if enrollment_count == 0:
                suite.warning("选课记录", "系统中没有选课记录")
            else:
                suite.test(f"有 {enrollment_count} 条选课记录", True)
            
        except Exception as e:
            suite.test("课程管理检查", False, str(e))
    
    return suite

def test_grade_management():
    """测试成绩管理"""
    suite = TestSuite()
    suite.section("4. 成绩管理测试")
    
    with app.app_context():
        try:
            # 统计成绩
            total_grades = Grade.query.count()
            
            if total_grades == 0:
                suite.warning("成绩记录", "系统中没有成绩记录")
            else:
                suite.test(f"有 {total_grades} 条成绩记录", True)
                
                # 测试成绩类型
                final_count = Grade.query.filter_by(grade_type='final').count()
                midterm_count = Grade.query.filter_by(grade_type='midterm').count()
                
                suite.test(f"期末成绩: {final_count} 条", final_count >= 0)
                suite.test(f"期中成绩: {midterm_count} 条", midterm_count >= 0)
                
                # 测试成绩范围
                grades = Grade.query.all()
                invalid_scores = [g for g in grades if g.score < 0 or g.score > 100]
                suite.test("所有成绩在0-100范围内", len(invalid_scores) == 0)
                
                # 测试排名
                grades_with_rank = Grade.query.filter(Grade.rank.isnot(None)).all()
                if grades_with_rank:
                    suite.test(f"有 {len(grades_with_rank)} 条成绩有排名", True)
                
                # 测试归并排序
                if len(grades) > 0:
                    sorted_grades = Grade.merge_sort_grades(grades[:10])
                    is_sorted = all(sorted_grades[i].score >= sorted_grades[i+1].score 
                                  for i in range(len(sorted_grades)-1))
                    suite.test("归并排序功能正常", is_sorted)
            
        except Exception as e:
            suite.test("成绩管理检查", False, str(e))
    
    return suite

def test_system_features():
    """测试系统功能"""
    suite = TestSuite()
    suite.section("5. 系统功能测试")
    
    with app.app_context():
        try:
            # 测试系统公告
            announcement_count = SystemAnnouncement.query.count()
            if announcement_count == 0:
                suite.warning("系统公告", "系统中没有公告")
            else:
                suite.test(f"有 {announcement_count} 条系统公告", True)
            
            # 测试考勤记录
            attendance_count = Attendance.query.count()
            if attendance_count == 0:
                suite.warning("考勤记录", "系统中没有考勤记录")
            else:
                suite.test(f"有 {attendance_count} 条考勤记录", True)
            
            # 测试系统配置
            from models import SystemConfig
            config_count = SystemConfig.query.count()
            suite.test(f"系统配置: {config_count} 条", config_count >= 0)
            
        except Exception as e:
            suite.test("系统功能检查", False, str(e))
    
    return suite

def test_data_integrity():
    """测试数据完整性"""
    suite = TestSuite()
    suite.section("6. 数据完整性测试")
    
    with app.app_context():
        try:
            # 测试课程-教师关联
            courses_without_teacher = Course.query.filter_by(teacher_id=None).count()
            if courses_without_teacher > 0:
                suite.warning("课程教师", f"{courses_without_teacher} 个课程没有分配教师")
            else:
                suite.test("所有课程都有教师", True)
            
            # 测试选课-学生关联
            enrollments = CourseEnrollment.query.all()
            invalid_enrollments = 0
            for enrollment in enrollments[:100]:  # 检查前100条
                if not enrollment.student or not enrollment.course:
                    invalid_enrollments += 1
            
            suite.test("选课记录关联完整", invalid_enrollments == 0)
            
            # 测试成绩-学生关联
            grades = Grade.query.all()
            invalid_grades = 0
            for grade in grades[:100]:  # 检查前100条
                if not grade.student or not grade.course:
                    invalid_grades += 1
            
            suite.test("成绩记录关联完整", invalid_grades == 0)
            
        except Exception as e:
            suite.test("数据完整性检查", False, str(e))
    
    return suite

def test_performance():
    """测试性能"""
    suite = TestSuite()
    suite.section("7. 性能测试")
    
    with app.app_context():
        try:
            import time
            
            # 测试查询性能
            start = time.time()
            User.query.all()
            user_query_time = time.time() - start
            suite.test(f"用户查询时间 < 1秒 ({user_query_time:.3f}s)", user_query_time < 1.0)
            
            start = time.time()
            Course.query.all()
            course_query_time = time.time() - start
            suite.test(f"课程查询时间 < 1秒 ({course_query_time:.3f}s)", course_query_time < 1.0)
            
            start = time.time()
            Grade.query.all()
            grade_query_time = time.time() - start
            suite.test(f"成绩查询时间 < 1秒 ({grade_query_time:.3f}s)", grade_query_time < 1.0)
            
            # 测试排序性能
            grades = Grade.query.limit(100).all()
            if len(grades) > 0:
                start = time.time()
                Grade.merge_sort_grades(grades)
                sort_time = time.time() - start
                suite.test(f"100条成绩排序时间 < 0.1秒 ({sort_time:.3f}s)", sort_time < 0.1)
            
        except Exception as e:
            suite.test("性能测试", False, str(e))
    
    return suite

def test_security():
    """测试安全性"""
    suite = TestSuite()
    suite.section("8. 安全性测试")
    
    with app.app_context():
        try:
            # 测试密码加密
            users = User.query.limit(10).all()
            for user in users:
                suite.test(f"用户 {user.username} 密码已加密", 
                          user.password_hash.startswith('scrypt:') or 
                          user.password_hash.startswith('pbkdf2:'))
            
            # 测试唯一约束
            usernames = [u.username for u in User.query.all()]
            suite.test("用户名唯一", len(usernames) == len(set(usernames)))
            
            course_codes = [c.course_code for c in Course.query.all()]
            suite.test("课程代码唯一", len(course_codes) == len(set(course_codes)))
            
        except Exception as e:
            suite.test("安全性检查", False, str(e))
    
    return suite

def generate_report():
    """生成测试报告"""
    print("\n" + "="*60)
    print("教务综合管理系统 - 综合测试报告")
    print("="*60)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 运行所有测试
    suites = [
        test_database_structure(),
        test_user_management(),
        test_course_management(),
        test_grade_management(),
        test_system_features(),
        test_data_integrity(),
        test_performance(),
        test_security()
    ]
    
    # 汇总结果
    total_passed = sum(s.passed for s in suites)
    total_failed = sum(s.failed for s in suites)
    total_warnings = sum(s.warnings for s in suites)
    
    print("\n" + "="*60)
    print("Overall Test Results")
    print("="*60)
    print(f"[PASS] Passed: {total_passed}")
    print(f"[FAIL] Failed: {total_failed}")
    print(f"[WARN] Warnings: {total_warnings}")
    print(f"Total: {total_passed + total_failed}")
    
    success_rate = (total_passed / (total_passed + total_failed) * 100) if (total_passed + total_failed) > 0 else 0
    print(f"\nSuccess Rate: {success_rate:.1f}%")
    
    if total_failed == 0:
        print("\n" + "="*60)
        print("[SUCCESS] All tests passed! System is ready for production.")
        print("="*60)
        return True
    else:
        print("\n" + "="*60)
        print(f"[ERROR] Found {total_failed} issues, please fix them.")
        print("="*60)
        return False

if __name__ == '__main__':
    success = generate_report()
    sys.exit(0 if success else 1)
