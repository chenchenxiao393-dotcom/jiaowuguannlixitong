from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

# 课程-学生关联表（增强版）
class CourseEnrollment(db.Model):
    __tablename__ = 'course_enrollment'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    enrollment_date = db.Column(db.DateTime, default=datetime.utcnow)
    enrollment_type = db.Column(db.String(20), default='elective')  # 'required'(必修) 或 'elective'(选修)
    assigned_by = db.Column(db.Integer, db.ForeignKey('user.id'))  # 谁分配的（管理员或学生自己）
    grade = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(20), default='active')  # active, dropped, completed
    
    course = db.relationship('Course', backref='enrollments')
    student = db.relationship('User', foreign_keys=[student_id], backref='enrollments')
    assigner = db.relationship('User', foreign_keys=[assigned_by])

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='active')  # active, inactive, pending
    approval_status = db.Column(db.String(20), default='approved')  # pending, approved, rejected
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # 审核人
    approved_at = db.Column(db.DateTime, nullable=True)  # 审核时间
    rejection_reason = db.Column(db.String(200), nullable=True)  # 拒绝原因
    
    real_name = db.Column(db.String(50))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    gender = db.Column(db.String(10))
    
    student_id = db.Column(db.String(20), unique=True)
    major = db.Column(db.String(50))
    class_name = db.Column(db.String(50))
    enrollment_year = db.Column(db.Integer)
    student_status = db.Column(db.String(20))
    
    teacher_id = db.Column(db.String(20), unique=True)
    department = db.Column(db.String(50))
    title = db.Column(db.String(50))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    courses_taught = db.relationship('Course', backref='teacher', lazy=True, foreign_keys='Course.teacher_id')
    # courses_enrolled 通过 CourseEnrollment 关联
    leave_requests = db.relationship('LeaveRequest', backref='student', lazy=True, foreign_keys='LeaveRequest.student_id')
    rewards_punishments = db.relationship('RewardPunishment', backref='student', lazy=True, foreign_keys='RewardPunishment.student_id')
    
    @property
    def courses_enrolled(self):
        """获取学生选修的所有课程"""
        enrollments = CourseEnrollment.query.filter_by(student_id=self.id, status='active').all()
        return [enrollment.course for enrollment in enrollments]
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(100), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # 允许为空，等待分配
    
    course_type = db.Column(db.String(20), default='elective')  # 'required'(必修) 或 'elective'(选修)
    credits = db.Column(db.Float, nullable=False)
    hours = db.Column(db.Integer)
    semester = db.Column(db.String(20))
    classroom = db.Column(db.String(50))
    schedule = db.Column(db.String(200))  # 上课时间，如"周一 1-2节"
    class_time = db.Column(db.String(100))  # 具体时间，如"08:00-09:40"
    max_students = db.Column(db.Integer, default=50)
    
    prerequisites = db.Column(db.String(200))
    grade_requirement = db.Column(db.String(50))
    major_requirement = db.Column(db.String(100))
    
    description = db.Column(db.Text)
    syllabus = db.Column(db.Text)
    textbook = db.Column(db.String(200))
    
    status = db.Column(db.String(20), default='pending')  # pending(待审核), active(已激活), inactive(已停用)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))  # 创建者（管理员或教师）
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'))  # 审核者
    approved_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    creator = db.relationship('User', foreign_keys=[created_by])
    approver = db.relationship('User', foreign_keys=[approved_by])
    
    attendances = db.relationship('Attendance', backref='course', lazy=True)
    leave_requests = db.relationship('LeaveRequest', backref='course', lazy=True)
    rewards_punishments = db.relationship('RewardPunishment', backref='course', lazy=True)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False)
    note = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    student = db.relationship('User', backref='attendances')

class LeaveRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    reason = db.Column(db.Text, nullable=False)
    
    status = db.Column(db.String(20), default='pending')
    approval_note = db.Column(db.Text)
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    approved_at = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    approver = db.relationship('User', foreign_keys=[approved_by])

class RewardPunishment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    
    type = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    points = db.Column(db.Integer, default=0)
    
    issued_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    issued_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    issuer = db.relationship('User', foreign_keys=[issued_by])

class SystemAnnouncement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), default='normal')
    target_role = db.Column(db.String(20))
    
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    creator = db.relationship('User', backref='announcements')

class SystemLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='logs')
    
    def save(self):
        db.session.add(self)
        db.session.commit()

class AcademicCalendar(db.Model):
    """校历事件"""
    __tablename__ = 'academic_calendar'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)  # holiday(假期), exam(考试), activity(活动), other(其他)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text)
    color = db.Column(db.String(20), default='#007bff')  # 事件颜色
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    creator = db.relationship('User', backref='calendar_events')


class Grade(db.Model):
    """成绩管理表"""
    __tablename__ = 'grade'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    score = db.Column(db.Float, nullable=False)  # 0-100分
    rank = db.Column(db.Integer, nullable=True)  # 排名
    grade_type = db.Column(db.String(20), default='final')  # final(期末), midterm(期中), quiz(小测), assignment(作业)
    
    # 录入信息
    entered_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # 录入人
    entered_at = db.Column(db.DateTime, default=datetime.utcnow)  # 录入时间
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # 更新时间
    
    # 备注信息
    note = db.Column(db.String(200))  # 备注
    
    # 关联关系
    course = db.relationship('Course', backref='grades')
    student = db.relationship('User', foreign_keys=[student_id], backref='grades')
    teacher = db.relationship('User', foreign_keys=[entered_by])
    
    # 唯一约束：同一学生在同一课程中同一类型的成绩只能有一条记录
    __table_args__ = (db.UniqueConstraint('course_id', 'student_id', 'grade_type', name='unique_grade'),)
    
    @staticmethod
    def merge_sort_grades(grades):
        """使用归并排序对成绩进行排序（稳定排序）"""
        if len(grades) <= 1:
            return grades
        
        mid = len(grades) // 2
        left = Grade.merge_sort_grades(grades[:mid])
        right = Grade.merge_sort_grades(grades[mid:])
        
        return Grade.merge(left, right)
    
    @staticmethod
    def merge(left, right):
        """归并两个已排序的数组"""
        result = []
        i = j = 0
        
        while i < len(left) and j < len(right):
            # 按分数降序排列，分数相同时保持原有顺序（稳定排序）
            if left[i].score >= right[j].score:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        
        result.extend(left[i:])
        result.extend(right[j:])
        return result
    
    @staticmethod
    def update_rankings(course_id, grade_type='final'):
        """更新指定课程的排名"""
        grades = Grade.query.filter_by(course_id=course_id, grade_type=grade_type).all()
        
        if not grades:
            return
        
        # 使用归并排序
        sorted_grades = Grade.merge_sort_grades(grades)
        
        # 更新排名（同分数学生排名相同）
        current_rank = 1
        for i, grade in enumerate(sorted_grades):
            if i > 0 and sorted_grades[i-1].score != grade.score:
                current_rank = i + 1
            grade.rank = current_rank
        
        db.session.commit()
    
    def __repr__(self):
        return f'<Grade {self.student.real_name}: {self.score}>'


class SystemConfig(db.Model):
    """系统配置"""
    __tablename__ = 'system_config'
    id = db.Column(db.Integer, primary_key=True)
    config_key = db.Column(db.String(50), unique=True, nullable=False)
    config_value = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(200))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    updater = db.relationship('User', backref='config_updates')
    
    @staticmethod
    def get_config(key, default=''):
        """获取配置值"""
        config = SystemConfig.query.filter_by(config_key=key).first()
        return config.config_value if config else default
    
    @staticmethod
    def set_config(key, value, description='', user_id=None):
        """设置配置值"""
        config = SystemConfig.query.filter_by(config_key=key).first()
        if config:
            config.config_value = value
            config.updated_by = user_id
            config.updated_at = datetime.utcnow()
        else:
            config = SystemConfig(
                config_key=key,
                config_value=value,
                description=description,
                updated_by=user_id
            )
            db.session.add(config)
        db.session.commit()
        return config
