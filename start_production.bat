@echo off
REM 教务管理系统启动脚本

echo ==========================================
echo 启动教务管理系统（生产环境）
echo ==========================================

REM 切换到脚本所在目录
cd /d %~dp0

REM 创建必要目录
if not exist logs mkdir logs
if not exist instance mkdir instance
if not exist static\avatars mkdir static\avatars

REM 激活虚拟环境
call venv\Scripts\activate

REM 设置环境变量
set FLASK_ENV=production

REM 启动服务器（使用waitress）
echo 正在启动服务器...
echo 访问地址: http://47.108.165.9:5000
echo 按 Ctrl+C 停止服务器
echo ==========================================

waitress-serve --host=0.0.0.0 --port=5000 --threads=4 app:app
