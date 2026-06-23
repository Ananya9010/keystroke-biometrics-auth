# keystroke-biometrics-auth
Behavioral biometric authentication system using FastAPI, React, Siamese Networks, and FAISS.

## Project Overview

This project implements a behavioral biometric authentication system that verifies users based on their typing patterns rather than relying solely on passwords.

The system captures keystroke dynamics, extracts timing features, generates embeddings using a Siamese Neural Network, and performs similarity search using FAISS for user verification.

---

## Tech Stack

### Frontend
- React.js
- Axios
- React Router

### Backend
- FastAPI
- SQLAlchemy
- MySQL

### Machine Learning
- PyTorch
- Siamese Neural Network

### Similarity Search
- FAISS

---

## Features

- User Registration
- User Login
- Keystroke Sample Collection
- Feature Extraction
- Siamese Network Training
- User Template Generation
- FAISS-based Verification
- Real-time Authentication

---

## Project Workflow

User
→ Register/Login
→ Enroll 10 typing samples
→ Store samples in database
→ Extract keystroke features
→ Generate embeddings using Siamese Network
→ Create user template
→ Store template in FAISS
→ Verify user during login

---

## Model Accuracy

Current evaluation accuracy: ~80%

---

## Installation

### Backend

```bash
pip install -r requirements.txt
uvicorn src.app.main:app --reload
