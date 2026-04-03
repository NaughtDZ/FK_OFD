@echo off
chcp 65001 >nul
title OFD转PDF转换器

echo ========================================
echo        OFD转PDF转换器
echo ========================================
echo.
echo 正在启动Python脚本...

python "%~dp0ofd_to_pdf_converter.py"

if errorlevel 1 (
    echo.
    echo 程序执行出错，请检查：
    echo 1. 是否已安装Python
    echo 2. 依赖库是否安装正确
    echo 3. 查看 ofd_converter.log 日志文件
    pause
)

echo.
echo 程序执行完毕
timeout /t 3