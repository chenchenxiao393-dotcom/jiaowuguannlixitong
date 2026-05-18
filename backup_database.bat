@echo off
REM 数据库备份脚本

echo ==========================================
echo 数据库备份
echo ==========================================

REM 切换到脚本所在目录
cd /d %~dp0

REM 创建备份目录
if not exist backup mkdir backup

REM 生成备份文件名（日期时间）
set BACKUP_NAME=course_system_%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%%time:~6,2%.db
set BACKUP_NAME=%BACKUP_NAME: =0%

REM 备份数据库
copy instance\course_system.db backup\%BACKUP_NAME%

echo 备份完成: backup\%BACKUP_NAME%
echo ==========================================

REM 删除30天前的备份（可选）
forfiles /p backup /s /m *.db /d -30 /c "cmd /c del @path" 2>nul

pause
