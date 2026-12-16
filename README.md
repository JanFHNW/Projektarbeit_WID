# Projektarbeit_WID

Einmalig: conda env create -f environment.yml (falls die Umgebung passanten noch fehlt)

Backend (Terminal 1):
conda activate passanten
cd backend
python -m uvicorn main:app --reload

Frontend (Terminal 2):
cd frontend
npm run dev
