# DenseNet121 eye module

Copy your original `runs/densenet121/best_model.pth` from runs.zip to `backend/models/best_model.pth`. Metadata is committed; the binary is intentionally kept local. SHA-256: 3da68e6811af1a100c520e865af25ce61910458a3f6ebc07d7ecd2615d0d6244.

In the existing Windows backend virtual environment, run:

```cmd
python -m pip install --upgrade pip setuptools wheel --index-url https://pypi.org/simple
python -m pip install torch==2.6.0+cpu torchvision==0.21.0+cpu --index-url https://pypi.org/simple --extra-index-url https://download.pytorch.org/whl/cpu
python manage.py migrate
python manage.py runserver
```

Sign in on the original website and open Eye Health. Upload a synthetic retinal fundus photograph and confirm the modality. Ordinary webcam images are not compatible. Optional history stores scores only. No diagnosis is produced. The checkpoint records square padding and 224-pixel input; black padding, bilinear resize and ImageNet normalization remain assumptions until confirmed against original training code. The original test report recorded 87.96% accuracy and 86.95% macro F1, not independently verified here. Do not use real patient data or treat the scores as clinical probabilities.

Run `python manage.py test health.test_eye_fundus` for endpoint tests.
