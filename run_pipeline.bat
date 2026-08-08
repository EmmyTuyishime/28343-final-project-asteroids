@echo off

cd /d "C:\Users\Gadget Store\28343_FinalProject"

call testenv\Scripts\activate

echo ========================================
echo Starting Asteroid Data Pipeline
echo ========================================

python extract.py
if errorlevel 1 goto ERROR

python transform.py
if errorlevel 1 goto ERROR

python load.py
if errorlevel 1 goto ERROR

python export.py
if errorlevel 1 goto ERROR

python migrate_to_cloud.py
if errorlevel 1 goto ERROR

echo.
echo ========================================
echo Pipeline completed successfully
echo Finished at %date% %time%
echo ========================================

exit /b 0

:ERROR
echo.
echo ========================================
echo PIPELINE FAILED
echo Failed at %date% %time%
echo ========================================

exit /b 1