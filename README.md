# Inventory Management Web App (Flask)

Simple inventory app with Products, Locations, and Product Movements. Includes a balance report by location.

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:FLASK_APP = "app.py"
$env:FLASK_ENV = "development"
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Seed sample data

```powershell
python seed.py
```

This creates 3-4 products, 3-4 locations, and 20+ movements including transfers.


## Screen Shots 

![alt text](image.png)
![alt text](image-1.png)
![alt text](image-2.png)
![alt text](image-3.png)
![alt text](image-4.png)
![alt text](image-5.png)
![alt text](image-6.png)