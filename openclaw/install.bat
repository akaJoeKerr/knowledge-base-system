@echo off
REM OpenClow Skill 安装脚本 (Windows)

set SKILL_NAME=knowledge-base
set SCRIPT_DIR=%~dp0

echo Installing OpenClaw Skill: %SKILL_NAME%
echo ===================================
echo.

REM 检查 skill 目录是否存在
if not exist "%SCRIPT_DIR%skills\%SKILL_NAME%" (
    echo Error: Skill directory not found at %SCRIPT_DIR%skills\%SKILL_NAME%
    exit /b 1
)

echo Skill directory found: %SCRIPT_DIR%skills\%SKILL_NAME%
echo.

REM 创建 OpenClow 工作区目录
set OPENCLOW_WORKSPACE=%USERPROFILE%\.openclaw\workspace\skills
echo Creating OpenClow workspace directory: %OPENCLOW_WORKSPACE%
if not exist "%OPENCLOW_WORKSPACE%" (
    mkdir "%OPENCLOW_WORKSPACE%"
)

REM 复制 skill 到工作区
echo Copying skill to workspace...
xcopy /E /I /Y "%SCRIPT_DIR%skills\%SKILL_NAME%" "%OPENCLOW_WORKSPACE%\%SKILL_NAME%\"

if %ERRORLEVEL% EQU 0 (
    echo Skill installed successfully to %OPENCLOW_WORKSPACE%\%SKILL_NAME%
) else (
    echo Failed to install skill
    exit /b 1
)

echo.
echo ===================================
echo Installation complete!
echo.
echo Next steps:
echo 1. Restart OpenClow to load the skill:
echo    openclow gateway restart
echo    or start a new chat with: /new
echo.
echo 2. Verify the skill is loaded:
echo    openclow skills list
echo.
echo 3. Start the Knowledge Base API:
echo    cd backend
echo    python -m venv venv
echo    venv\Scripts\activate
echo    pip install -r requirements.txt
echo    python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
echo.
echo 4. Test the skill:
echo    openclow agent --message "搜索关于API限流的文档"
echo.

pause
