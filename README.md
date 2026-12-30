# Check MyCure

A Django health assistant for checking symptoms, reviewing past checks and finding nearby clinics.

**Tech stack**  Django REST Framework · SQLite · JavaScript · optional DenseNet121

## What to try

Enter a symptom description in the chatbot, review previous checks and search for clinics by location. The emergency profile also stores contacts and records SOS events.

## How it works

The [health routes](backend/health/urls.py) connect the browser to [Django handlers](backend/health/views.py) for symptoms and clinic discovery, and [fundus screening](backend/health/eye_views.py) for experimental eye-image analysis.

## Run locally

Use Python 3.11 with the Windows Python launcher. Use Git and Windows Command Prompt.

```cmd
git clone https://github.com/Anurag20048/checkmycure.git
cd checkmycure
cd backend
py -3.11 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

Open [Check MyCure](http://127.0.0.1:8000/). See [the environment template](backend/.env.example) for local settings and optional messaging credentials.

### Optional eye analysis

The eye page uses the DenseNet121 retinal fundus classifier. See [model installation and checkpoint placement](backend/models/README.md) for the matching CPU wheels, metadata and local weights. The base application does not require PyTorch.

## Verification

Run the [CI checks](.github/workflows/ci.yml) from `backend` with the environment active.

```cmd
python manage.py check
python manage.py test
```

## Scope and limitations

External SOS delivery needs a configured provider. Eye screening is experimental: the supplied training report is not independent clinical validation, and exact image normalization remains unconfirmed.

## Author

[Anurag Pareek](https://github.com/Anurag20048)
