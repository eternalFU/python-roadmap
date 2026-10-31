@echo off
chcp 65001 >nul
cd /d "D:\python_project\python-roadmap"
call ".venv\Scripts\activate.bat"
echo.
echo ================================================
echo  Python 学习仓库
echo  当前目录：%CD%
echo  虚拟环境：已激活
echo.
echo  运行某个练习，例如：
echo    python d04_module\main.py
echo ================================================
echo.
cmd /k
