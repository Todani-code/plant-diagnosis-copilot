# \# Plant Diagnosis Copilot

# 

# Helps plant operators spot equipment problems and find the matching procedure.

# 

# > \*\*Safety:\*\* This is a teaching prototype with invented limits and procedures.

# > Do not use it to operate a real plant.

# 

# \## How it works

# 

# Simulator → API → anomaly detector → database → dashboard.

# The API also searches SOP PDFs and returns file and page citations.

# 

# \## Setup (Windows PowerShell)

# 

# ```powershell

# python -m venv .venv

# .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt

# .\\.venv\\Scripts\\python.exe scripts\\make\_sample\_sop.py

# ```

# 

# \## Run

# 

# Use a separate terminal for each command:

# 

# ```powershell

# .\\.venv\\Scripts\\python.exe -m uvicorn app.main:app

# .\\.venv\\Scripts\\python.exe -m streamlit run dashboard\\streamlit\_app.py

# .\\.venv\\Scripts\\python.exe -m simulator.simulate

# ```

# 

# \## Test

# 

# ```powershell

# .\\.venv\\Scripts\\python.exe -m pytest

# ```
##DEMO
[streamlit-streamlit_app-2026-12-13-03-40-50.webm](https://github.com/user-attachments/assets/354b1330-4dbf-4a25-a53a-af4a96055e85)



