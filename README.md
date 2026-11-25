# AgriScan — AI-Powered Apple Leaf Disease Detection

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-brightgreen)](https://agri-scan-theta.vercel.app)
[![Backend API](https://img.shields.io/badge/API- FastAPI-blue)](https://agriscan-api.vercel.app/api/health)

AgriScan is a full-stack machine learning application that analyzes apple leaf images and classifies them into two categories: **Healthy** and **Apple Scab**.

The application combines handcrafted image feature extraction, a Support Vector Machine (SVM) classifier, a React frontend, a FastAPI backend, and Supabase for persistent data storage.

## Live Application

- **Frontend:** https://agri-scan-theta.vercel.app
- **Backend API:** https://agriscan-api.vercel.app
- **API Health Check:** https://agriscan-api.vercel.app/api/health

## Features

- **AI Leaf Diagnosis:** Upload apple leaf images for disease classification.
- **Image Feature Extraction:** Extract RGB, HSV, and GLCM texture features.
- **Machine Learning Classification:** Predict Healthy or Apple Scab using an SVM with an RBF kernel.
- **Prediction Probabilities:** Display model-estimated class probabilities.
- **Batch Diagnosis:** Analyze multiple leaf images.
- **Scan History:** Access previously saved prediction records.
- **Model Analytics:** View prediction statistics and disease distribution.
- **Cloud Storage:** Store prediction records and images using Supabase.
- **Responsive Dashboard:** Access the application through a modern React interface.

## Machine Learning

### Dataset

The project uses a selected subset of the PlantVillage dataset.

| Category | Number of images |
|---|---:|
| Healthy | 1,645 |
| Apple Scab | 630 |
| **Total** | **2,275** |

### Feature Extraction

The model uses 16 handcrafted features:

- 6 RGB statistical features
- 6 HSV statistical features
- 4 GLCM texture features

### Classification Model

- Algorithm: Support Vector Machine
- Kernel: RBF
- Regularization parameter: C = 10
- Class weighting: Balanced
- Probability estimates: Enabled

The trained model is stored at:

`models/agriscan_svm_rbf_c10.joblib`

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| Machine Learning | Scikit-learn, NumPy, Scikit-image |
| Image Processing | Pillow |
| Model Persistence | Joblib |
| Database | Supabase |
| Image Storage | Supabase Storage |
| Deployment | Vercel |
| Testing | Pytest |

## Architecture

```text
                  USER
                   |
                   v
          React + Vite Frontend
                   |
                   v
             FastAPI Backend
                   |
          +--------+--------+
          |                 |
          v                 v
    Image Processing    Supabase
          |             Database
          v                 |
   Feature Extraction       |
          |                 |
          v                 |
      Trained SVM            |
          |                 |
          v                 |
   Healthy / Apple Scab      |
          |                 |
          +--------+--------+
                   |
                   v
            Prediction Result
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Ashwini8686/AgriScan.git
cd AgriScan
```

### 2. Set up the Python environment

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root.

Configure the following variables:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_SECRET_KEY=your_supabase_secret_key
SUPABASE_BUCKET=agriscan-images
AGRISCAN_ALLOWED_ORIGINS=http://localhost:5173
```

Never commit `.env` or expose your Supabase secret key.

### 4. Start the backend

From the project root:

```powershell
uvicorn api:app --reload --port 8000
```

Backend API:

`http://localhost:8000`

### 5. Configure and start the frontend

Open a second terminal:

```powershell
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

Start the development server:

```powershell
npm run dev
```

Open the local URL provided by Vite.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check API and model status |
| POST | `/api/predict` | Predict disease from an image |
| GET | `/api/history` | Retrieve prediction history |
| GET | `/api/metrics` | Retrieve prediction analytics |
| GET | `/api/images/{record_id}` | Retrieve a stored prediction image |

Interactive API documentation is available at:

`https://agriscan-api.vercel.app/docs`

## Deployment

AgriScan is deployed using Vercel.

- Frontend and backend are deployed as separate Vercel projects.
- The frontend communicates with the backend through the `VITE_API_URL` environment variable.
- The backend connects to Supabase using server-side environment variables.
- CORS is configured through `AGRISCAN_ALLOWED_ORIGINS`.

## Project Structure

```text
AgriScan/
├── api.py
├── app/
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── models/
├── notebooks/
├── reports/
├── scripts/
├── src/
│   ├── prediction.py
│   ├── feature_extraction.py
│   └── database.py
├── tests/
├── requirements.txt
├── pyproject.toml
├── vercel.json
└── README.md
```

## Limitations

AgriScan is an academic machine learning prototype.

Its current evaluation uses an image-level train/test split. Independent performance on unseen physical leaves and real-world field images has not yet been established.

Model-estimated probabilities should not be interpreted as guaranteed diagnostic confidence. The application should not replace professional agricultural advice.

## Future Improvements

- Expand disease classification to additional crops and diseases.
- Evaluate performance on independent field-collected images.
- Improve model generalization and robustness.
- Introduce more advanced computer vision approaches.
- Add additional agricultural advisory capabilities.

## Author

**Ashwini**

Computer Science and Engineering Student

GitHub: https://github.com/Ashwini8686

---

*AgriScan — Bringing machine learning into plant health monitoring.*