from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Course, SystemAnnouncement
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# 注册蓝图
from routes.admin import admin_bp
from routes.teacher import teacher_bp
from routes.student import student_bp

app.register_blueprint(admin_bp)
app.register_blueprint(teacher_bp)
app.register_blueprint(student_bp)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        elif current_user.role == 'student':
            return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            # 检查账号状态
            if user.status == 'frozen':
                flash('账号已被冻结，请联系管理员', 'danger')
                return redirect(url_for('login'))
            
            # 检查审核状态
            if user.approval_status == 'pending':
                flash('您的账号正在审核中，请耐心等待管理员审核', 'warning')
                return redirect(url_for('login'))
            
            if user.approval_status == 'rejected':
                reason = user.rejection_reason or '未说明原因'
                flash(f'您的注册申请已被拒绝。原因：{reason}', 'danger')
                return redirect(url_for('login'))
            
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        from models import SystemConfig
        
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        real_name = request.form.get('real_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
            return redirect(url_for('register'))
        
        # 检查是否需要审核
        require_approval = SystemConfig.get_config('require_registration_approval', 'false')
        
        if require_approval == 'true':
            # 需要审核
            user = User(
                username=username, 
                role=role, 
                status='inactive',  # 未激活
                approval_status='pending',  # 待审核
                real_name=real_name,
                email=email,
                phone=phone
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            flash('注册成功！您的账号需要管理员审核后才能登录，请耐心等待。', 'info')
        else:
            # 不需要审核，直接激活
            user = User(
                username=username, 
                role=role, 
                status='active',
                approval_status='approved',
                real_name=real_name,
                email=email,
                phone=phone
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            flash('注册成功，请登录', 'success')
        
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/calendar')
@login_required
def view_calendar():
    """查看校历（所有用户）"""
    from models import AcademicCalendar
    from datetime import date, datetime
    import calendar
    
    # 获取年月参数，默认为当前年月
    year = request.args.get('year', type=int, default=date.today().year)
    month = request.args.get('month', type=int, default=date.today().month)
    
    # 获取所有事件
    events = AcademicCalendar.query.all()
    today = date.today()
    
    # 生成日历数据
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]
    
    # 为每一天创建事件映射
    events_by_date = {}
    for event in events:
        current_date = event.start_date
        while current_date <= event.end_date:
            if current_date.year == year and current_date.month == month:
                date_str = current_date.strftime('%Y-%m-%d')
                if date_str not in events_by_date:
                    events_by_date[date_str] = []
                events_by_date[date_str].append(event)
            current_date = date.fromordinal(current_date.toordinal() + 1)
    
    # 计算上个月和下个月
    if month == 1:
        prev_month = 12
        prev_year = year - 1
    else:
        prev_month = month - 1
        prev_year = year
    
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year
    
    return render_template('calendar.html', 
                         calendar_data=cal,
                         year=year, 
                         month=month,
                         month_name=month_name,
                         events=events,
                         events_by_date=events_by_date,
                         today=today,
                         prev_year=prev_year,
                         prev_month=prev_month,
                         next_year=next_year,
                         next_month=next_month)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('无权访问', 'danger')
        return redirect(url_for('index'))
    
    from models import LeaveRequest
    stats = {
        'total_students': User.query.filter_by(role='student').count(),
        'total_teachers': User.query.filter_by(role='teacher').count(),
        'total_courses': Course.query.count(),
        'pending_leaves': LeaveRequest.query.filter_by(status='pending').count()
    }
    
    return render_template('admin/dashboard.html', stats=stats)

@app.route('/teacher/dashboard')
@login_required
def teacher_dashboard():
    if current_user.role != 'teacher':
        flash('无权访问', 'danger')
        return redirect(url_for('index'))
    
    from models import LeaveRequest
    courses = Course.query.filter_by(teacher_id=current_user.id).all()
    pending_leaves = LeaveRequest.query.join(Course).filter(
        Course.teacher_id == current_user.id,
        LeaveRequest.status == 'pending'
    ).count()
    
    # 获取系统公告
    announcements = SystemAnnouncement.query.filter(
        (SystemAnnouncement.target_role == 'all') | 
        (SystemAnnouncement.target_role == 'teacher')
    ).order_by(SystemAnnouncement.created_at.desc()).limit(5).all()
    
    return render_template('teacher/dashboard.html', courses=courses, pending_leaves=pending_leaves, announcements=announcements)

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        flash('无权访问', 'danger')
        return redirect(url_for('index'))
    
    # 获取学生的选课记录
    from models import CourseEnrollment
    enrollments = CourseEnrollment.query.filter_by(student_id=current_user.id, status='active').all()
    enrolled_courses = [e.course for e in enrollments]
    
    announcements = SystemAnnouncement.query.filter(
        (SystemAnnouncement.target_role == 'all') | (SystemAnnouncement.target_role == 'student')
    ).order_by(SystemAnnouncement.created_at.desc()).limit(5).all()
    
    return render_template('student/dashboard.html', courses=enrolled_courses, announcements=announcements)

if __name__ == '__main__':
    with app.app_context():
        # 只创建表结构，不删除数据
        db.create_all()
        
        # 检查是否需要创建默认管理员（只在首次运行时）
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin', 
                role='admin', 
                real_name='系统管理员',
                status='active',
                approval_status='approved'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('✓ 默认管理员账号已创建: admin / admin123')
        
        # 显示数据库位置
        print(f'📁 数据库位置: {app.config["SQLALCHEMY_DATABASE_URI"]}')
    
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    
    print('\n' + '='*60)
    print('🚀 教务综合管理系统 - 局域网模式')
    print('='*60)
    print(f'本机访问: http://127.0.0.1:5000')
    print(f'局域网访问: http://{local_ip}:5000')
    print('='*60)
    print('📱 其他设备访问方式：')
    print(f'   在同一局域网内的设备浏览器输入: http://{local_ip}:5000')
    print('='*60)
    print('⚠️  注意事项：')
    print('   1. 确保防火墙允许5000端口访问')
    print('   2. 所有设备需在同一局域网内')
    print('   3. 按 Ctrl+C 停止服务器')
    print('='*60 + '\n')
    
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
