#!/bin/bash
# 生产环境启动脚本

echo "=========================================="
echo "启动教务管理系统（生产环境）"
echo "=========================================="

# 创建必要的目录
mkdir -p logs
mkdir -p instance
mkdir -p static/avatars

# 激活虚拟环境
source venv/bin/activate

# 设置环境变量
export FLASK_ENV=production
export SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')

# 初始化数据库（首次运行）
if [ ! -f "instance/course_system.db" ]; then
    echo "初始化数据库..."
    python3 rebuild_database.py
fi

# 启动Gunicorn
echo "启动Gunicorn服务器..."
gunicorn -c gunicorn_config.py app:app

echo "=========================================="
echo "服务器已启动"
echo "访问地址: http://你的服务器IP:5000"
echo "=========================================="
