# SkinAI Platform 🔬

An advanced, AI-powered skin lesion detection and classification platform built with Flask and TensorFlow.

![SkinAI Dashboard Concept](https://img.shields.io/badge/Status-Active-brightgreen)
![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Framework-Flask-black)
![TensorFlow](https://img.shields.io/badge/AI-TensorFlow%20%7C%20Keras-orange)

## 🌟 Features

- **AI-Powered Inference**: Uses a fine-tuned VGG16 deep learning model for classification.
- **Explainable AI (XAI)**: Breaks down the AI's confidence levels and maps visual features to the clinical **ABCDE screening criteria**.
- **User Authentication**: Secure local database (SQLite) and session management with Flask-Login.
- **Modern UI**: Clinical tech aesthetic with glassmorphism, dynamic gauges, and responsive mobile-friendly layouts.
- **Session History**: Tracks your previous uploads and diagnoses locally.

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/your-username/skinai-platform.git
cd skinai-platform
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

### 4. Add your Model
Download your trained VGG16 `.h5` model and place it in the `model/` directory. Update the `MODEL_PATH` in `config.py` if the filename differs from the default `vgg16_malignant_benign.h5`. 
*(Note: The model is not included in the repository due to GitHub file size limits).*

### 5. Run the Application
```bash
python app.py
```
Visit `http://127.0.0.1:5000` in your web browser.

## ⚠️ Medical Disclaimer
This software is provided for **educational and research purposes only**. The AI classification is not a substitute for professional medical diagnosis. Always consult a qualified healthcare provider for medical concerns.
