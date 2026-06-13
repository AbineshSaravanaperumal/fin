"""
Day 3 Runner — starts FastAPI server
Run: python run_day3.py

After starting, visit:
  http://localhost:8000/docs  — interactive API explorer
  http://localhost:8000/api/health — health check
"""
import subprocess, sys
subprocess.run([sys.executable, "-m", "uvicorn", "api.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"])
