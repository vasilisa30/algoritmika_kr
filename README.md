# Algoritmika (Django + React)

## One-time setup
```powershell
.\setup.ps1
```
Edit `backend\.env` — set your SQL Server `DB_USER` and `DB_PASSWORD`.

## Run
```powershell
.\start.ps1
```
- Site: http://localhost:5173
- API: http://127.0.0.1:8000/api/

Login with username/password from table `student`.

## If pip shows D\x00j\x00a\x00n\x00g\x00o
Files were saved as UTF-16. Run:
```powershell
.\setup.ps1
```
or `node tools/utf8-fix.mjs`