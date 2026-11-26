@echo off
title Emergency Screen Reset
echo Resetting your phone screen back to normal...
"engine\adb.exe" shell wm size reset
"engine\adb.exe" shell wm density reset
echo.
echo Phone screen has been restored to default!
pause
