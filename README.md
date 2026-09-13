# Check MyCure

> A healthcare-assistance web application combining symptom guidance, conversational support, eye-health tools, emergency workflows, and nearby healthcare discovery.

[![CI](https://github.com/Anurag20048/checkmycure/actions/workflows/ci.yml/badge.svg)](https://github.com/Anurag20048/checkmycure/actions/workflows/ci.yml)

## 🚀 Overview
Check MyCure brings everyday health-assistance workflows into one web application. It combines symptom-based guidance, conversational support, optional eye-image analysis, emergency profile and SOS workflows, and location-based healthcare discovery through a Django REST backend and browser frontend.

## ✨ Features
- User registration and authentication
- Symptom checker and health guidance
- Health chatbot with natural-language input handling
- Eye-health conversational support
- YOLO-based eye-image analysis
- Personal health-check history
- Emergency medical profile and contacts
- SOS event logging
- Browser geolocation
- Nearby clinic and healthcare-facility discovery
- Django REST API
- Responsive web frontend
- Automated tests and GitHub Actions CI

## 🛠️ Tech Stack
Python · Django 5 · Django REST Framework · SQLite · HTML/CSS/JavaScript · OpenCV · Ultralytics YOLO · Rasa · OpenStreetMap · Browser Geolocation API · Pytest · GitHub Actions

## 📦 Installation
```bash
git clone https://github.com/Anurag20048/checkmycure.git
cd checkmycure/backend
python -m venv .venv
```

Windows:
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

## ▶️ Usage
```bash
python manage.py runserver 8000
```
Open `http://127.0.0.1:8000/`.

## 📁 Project Structure
```text
checkmycure/
├── backend/
│   ├── api/
│   ├── health/
│   ├── emergency/
│   ├── insights/
│   └── manage.py
├── frontend/
├── rasa/
└── README.md
```

## 🔧 Configuration
Use `backend/.env.example` for supported environment variables. Optional AI, Rasa, location, and notification integrations are configured through environment settings.

## 🧪 Running Tests
```powershell
cd backend
python manage.py check
python manage.py test
```

## 🗺️ Roadmap
- [ ] Expand healthcare provider discovery
- [ ] Improve personalized health insights
- [ ] Add richer appointment workflows
- [ ] Expand analytics and reporting

## 🤝 Contributing
Pull requests are welcome. For major changes, open an issue first.

## 📄 License
See the `LICENSE` file.

## 👤 Author
**Anurag Pareek**
- GitHub: https://github.com/Anurag20048
