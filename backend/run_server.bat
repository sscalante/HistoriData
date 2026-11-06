@echo off
cd /d %~dp0
.venv\Scripts\uvicorn.exe app.api.server:app --reload --port 8000
