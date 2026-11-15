
# AgriScan

Machine Learning-Based Apple Leaf Disease Detection System.

## Project Overview

AgriScan is a machine learning prototype that classifies apple leaf
images into two categories:

- Healthy
- Apple Scab

The system extracts handcrafted RGB, HSV and GLCM texture features
and uses a Support Vector Machine classifier with an RBF kernel.

## Dataset

Selected PlantVillage dataset subset:

| Class | Images |
|---|---:|
| Healthy | 1,645 |
| Apple Scab | 630 |
| Total | 2,275 |

## Features

- Apple leaf image upload
- RGB, HSV and GLCM feature extraction
- SVM-based image classification
- Model-estimated class probabilities
- SQLite prediction history
- Model comparison and evaluation dashboard

## Technology Stack

- Python
- Streamlit
- NumPy
- Pandas
- Pillow
- Scikit-image
- Scikit-learn
- SQLite

## Installation

Clone or download the project.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Train the Final Model

Run from the AgriScan project root:

```bash
python src/train_final_model.py
```

The model is saved to:

```text
models/agriscan_svm_rbf_c10.joblib
```

## Run the Dashboard

Run from the AgriScan project root:

```bash
streamlit run app/main.py
```

The dashboard will open in your browser.

## Limitations

AgriScan is an academic prototype. Its current evaluation uses
an image-level train/test split. Independent performance on
unseen physical leaves and real-world field images has not
yet been established.

The output should not be treated as a definitive agricultural diagnosis.
