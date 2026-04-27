@echo off
cd C:\Users\User\Desktop\pos_api\pos_api
call ..\venv\Scripts\activate
uvicorn main:app --reload
pause
