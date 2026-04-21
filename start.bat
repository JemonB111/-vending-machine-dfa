@echo off
chcp 65001 > nul
echo.
echo ==========================================
echo   有穷自动机 - 自动售卖机模拟器
echo ==========================================
echo.

REM 检测 conda 环境
call conda activate cv-learn 2>nul
if %errorlevel% neq 0 (
    echo [INFO] cv-learn 环境未找到，尝试使用当前 Python...
)

echo [1/2] 安装依赖...
pip install flask flask-cors -q

echo.
echo [2/2] 启动服务器...
echo.
echo   请在浏览器打开: http://127.0.0.1:5000
echo.
python app.py
pause
