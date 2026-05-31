# SkinAI - Skin Cancer Detection App

An AI-powered web application that analyzes dermoscopy images and classifies skin lesions as Benign or Malignant using a VGG16 deep learning model.

---

## Features

- User login and registration system
- Dashboard with session statistics (total scans, malignant cases, benign cases)
- Upload dermoscopy images for AI analysis
- Diagnosis with confidence score
- AI Explainability (visual feature breakdown and ABCDE criteria mapping)
- Session history management

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python + Flask |
| AI Model | VGG16 (Transfer Learning + Fine-Tuning) |
| Database | SQLite |
| Frontend | HTML + Vanilla CSS |

---

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/notZorin/skinai.git
cd skinai
```

### 2. Set up the virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add the Model
Download the trained VGG16 `.h5` model and place it in the `model/` directory. Ensure the filename is `vgg16_malignant_benign.h5`. 

### 5. Run the Application
```bash
python app.py
```
Visit `http://127.0.0.1:5000` in your web browser.

---

## Medical Disclaimer

This software is provided for educational and research purposes only. The AI classification is not a substitute for professional medical diagnosis. Always consult a qualified healthcare provider for medical concerns.
