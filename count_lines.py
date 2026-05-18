"""
代码行数统计工具
统计项目中各类文件的代码行数
"""
import os
from pathlib import Path

def count_lines_in_file(file_path):
    """统计单个文件的行数"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return len(f.readlines())
    except:
        try:
            with open(file_path, 'r', encoding='gbk') as f:
                return len(f.readlines())
        except:
            return 0

def count_project_lines():
    """统计项目代码行数"""
    
    # 定义要统计的文件类型
    file_types = {
        'Python源代码': ['.py'],
        'HTML模板': ['.html'],
        'CSS样式': ['.css'],
        'JavaScript': ['.js'],
        'Markdown文档': ['.md'],
        '批处理脚本': ['.bat'],
        '文本文件': ['.txt'],
    }
    
    # 排除的目录
    exclude_dirs = {'__pycache__', 'venv', 'env', '.git', 'node_modules', 'backups', '.vscode'}
    
    # 统计结果
    stats = {key: {'files': [], 'lines': 0, 'count': 0} for key in file_types.keys()}
    
    # 遍历项目目录
    project_root = Path('.')
    
    for root, dirs, files in os.walk(project_root):
        # 排除特定目录
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for file in files:
            file_path = Path(root) / file
            file_ext = file_path.suffix.lower()
            
            # 判断文件类型
            for file_type, extensions in file_types.items():
                if file_ext in extensions:
                    lines = count_lines_in_file(file_path)
                    if lines > 0:
                        stats[file_type]['files'].append({
                            'path': str(file_path),
                            'lines': lines
                        })
                        stats[file_type]['lines'] += lines
                        stats[file_type]['count'] += 1
                    break
    
    return stats

def generate_report(stats):
    """生成统计报告"""
    
    report = []
    report.append('=' * 80)
    report.append('教务综合管理系统 - 代码行数统计报告')
    report.append('=' * 80)
    report.append('')
    
    # 总览
    total_lines = sum(stat['lines'] for stat in stats.values())
    total_files = sum(stat['count'] for stat in stats.values())
    
    report.append('## 总览')
    report.append(f'总文件数：{total_files} 个')
    report.append(f'总代码行数：{total_lines:,} 行')
    report.append('')
    
    # 按类型统计
    report.append('## 按文件类型统计')
    report.append('')
    report.append(f'{"文件类型":<20} {"文件数":<10} {"代码行数":<15} {"占比":<10}')
    report.append('-' * 80)
    
    for file_type, data in sorted(stats.items(), key=lambda x: x[1]['lines'], reverse=True):
        if data['count'] > 0:
            percentage = (data['lines'] / total_lines * 100) if total_lines > 0 else 0
            report.append(f'{file_type:<20} {data["count"]:<10} {data["lines"]:>10,} 行    {percentage:>6.2f}%')
    
    report.append('')
    
    # 详细文件列表
    report.append('## 详细文件列表')
    report.append('')
    
    for file_type, data in sorted(stats.items(), key=lambda x: x[1]['lines'], reverse=True):
        if data['count'] > 0:
            report.append(f'### {file_type} ({data["count"]} 个文件，{data["lines"]:,} 行)')
            report.append('')
            
            # 按行数排序
            sorted_files = sorted(data['files'], key=lambda x: x['lines'], reverse=True)
            
            for file_info in sorted_files:
                report.append(f'  {file_info["lines"]:>6} 行  {file_info["path"]}')
            
            report.append('')
    
    # 核心源代码位置
    report.append('## 核心源代码位置')
    report.append('')
    report.append('### Python后端代码')
    report.append('  - app.py                    # 主应用入口')
    report.append('  - models.py                 # 数据模型定义')
    report.append('  - config.py                 # 配置文件')
    report.append('  - routes/                   # 路由模块（蓝图）')
    report.append('    ├── admin.py              # 管理员路由')
    report.append('    ├── teacher.py            # 教师路由')
    report.append('    └── student.py            # 学生路由')
    report.append('')
    report.append('### HTML前端模板')
    report.append('  - templates/                # 模板目录')
    report.append('    ├── base.html             # 基础模板')
    report.append('    ├── login.html            # 登录页面')
    report.append('    ├── register.html         # 注册页面')
    report.append('    ├── admin/                # 管理员模板')
    report.append('    ├── teacher/              # 教师模板')
    report.append('    └── student/              # 学生模板')
    report.append('')
    report.append('### CSS样式文件')
    report.append('  - static/css/               # 样式目录')
    report.append('    └── mobile.css            # 移动端样式')
    report.append('')
    report.append('### JavaScript脚本')
    report.append('  - static/js/                # 脚本目录')
    report.append('')
    report.append('### 工具脚本')
    report.append('  - rebuild_database.py       # 数据库重建')
    report.append('  - update_database.py        # 数据库更新')
    report.append('  - check_database.py         # 数据库检查')
    report.append('  - backup_and_restore.py     # 备份恢复')
    report.append('')
    
    # 项目结构
    report.append('## 完整项目结构')
    report.append('')
    report.append('```')
    report.append('教务综合管理系统/')
    report.append('├── app.py                          # 主应用（Flask应用入口）')
    report.append('├── models.py                       # 数据模型（8个数据表）')
    report.append('├── config.py                       # 配置文件')
    report.append('├── requirements.txt                # 依赖包列表')
    report.append('│')
    report.append('├── routes/                         # 路由模块（蓝图架构）')
    report.append('│   ├── admin.py                    # 管理员路由（用户、课程、公告等）')
    report.append('│   ├── teacher.py                  # 教师路由（课程、成绩、考勤等）')
    report.append('│   └── student.py                  # 学生路由（选课、成绩、考勤等）')
    report.append('│')
    report.append('├── templates/                      # HTML模板')
    report.append('│   ├── base.html                   # 基础模板（导航、布局）')
    report.append('│   ├── login.html                  # 登录页面')
    report.append('│   ├── register.html               # 注册页面')
    report.append('│   ├── admin/                      # 管理员模板（15+页面）')
    report.append('│   ├── teacher/                    # 教师模板（10+页面）')
    report.append('│   └── student/                    # 学生模板（10+页面）')
    report.append('│')
    report.append('├── static/                         # 静态资源')
    report.append('│   ├── css/                        # 样式文件')
    report.append('│   │   └── mobile.css              # 移动端优化样式')
    report.append('│   ├── js/                         # JavaScript脚本')
    report.append('│   ├── images/                     # 图片资源')
    report.append('│   └── avatars/                    # 用户头像')
    report.append('│')
    report.append('├── instance/                       # 实例数据')
    report.append('│   ├── course_system.db            # SQLite数据库')
    report.append('│   └── backups/                    # 数据库备份')
    report.append('│')
    report.append('├── logs/                           # 日志文件')
    report.append('│   ├── access.log                  # 访问日志')
    report.append('│   └── error.log                   # 错误日志')
    report.append('│')
    report.append('├── docs/                           # 文档目录')
    report.append('│   ├── 教务综合管理系统-设计说明书.md')
    report.append('│   └── 过程性研发文档/')
    report.append('│')
    report.append('├── 工具脚本/')
    report.append('│   ├── rebuild_database.py         # 数据库重建脚本')
    report.append('│   ├── update_database.py          # 数据库更新脚本')
    report.append('│   ├── check_database.py           # 数据库检查脚本')
    report.append('│   ├── backup_and_restore.py       # 备份恢复脚本')
    report.append('│   └── count_lines.py              # 代码统计脚本')
    report.append('│')
    report.append('├── 部署文件/')
    report.append('│   ├── start_production.bat        # Windows启动脚本')
    report.append('│   ├── gunicorn_config.py          # Gunicorn配置')
    report.append('│   ├── nginx_config.conf           # Nginx配置')
    report.append('│   └── course_system.service       # Systemd服务配置')
    report.append('│')
    report.append('└── 说明文档/')
    report.append('    ├── README.md                   # 项目说明')
    report.append('    ├── 部署指南.md                 # 部署文档')
    report.append('    ├── 阿里云部署指南.md           # 阿里云部署')
    report.append('    └── 各功能说明.md               # 功能说明文档')
    report.append('```')
    report.append('')
    
    report.append('=' * 80)
    report.append('统计完成')
    report.append('=' * 80)
    
    return '\n'.join(report)

if __name__ == '__main__':
    print('正在统计代码行数...\n')
    
    stats = count_project_lines()
    report = generate_report(stats)
    
    # 输出到控制台
    print(report)
    
    # 保存到文件
    with open('代码统计报告.txt', 'w', encoding='utf-8') as f:
        f.write(report)
    
    print('\n✓ 统计报告已保存到：代码统计报告.txt')
