<div align="center">

```
   ___        _____    ____ _____   _   _       _                _
  / \ \      / / ___| / ___|___ /  | | | |_ __ | | ___   __ _  __| |
 / _ \ \ /\ / /\___ \ \___ \ |_ \  | | | | '_ \| |/ _ \ / _` |/ _` |
/ ___ \ V  V /  ___) | ___) |__) | | |_| | |_) | | (_) | (_| | (_| |
/_/   \_\_/\_/  |____/ |____/____/   \___/| .__/|_|\___/ \__,_|\__,_|
                                          |_|
```

# 🚀 AWS S3 File Upload System

**A clean, beginner-friendly full-stack file upload service powered by FastAPI and AWS S3.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![AWS S3](https://img.shields.io/badge/AWS-S3-FF9900?logo=amazons3&logoColor=white)](https://aws.amazon.com/s3/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](#-license)
[![Made with ❤️](https://img.shields.io/badge/Made%20with-%E2%9D%A4-red)](#-about-the-developer)

</div>

---

## 📖 About This Project

This project is a minimal yet production-flavored **file upload system** that lets users pick a file in the browser, sends it to a FastAPI backend, and stores it in an **AWS S3** bucket. The frontend is a single static page with a modern, glass-morphism dashboard UI; the backend is one Python file that talks to S3 via **boto3**. It is intentionally compact so beginners can read every line, while still demonstrating real cloud-storage integration, CORS handling, and end-to-end error reporting.

---

## ✨ Features

- 🎨 **Modern dashboard UI** — gradient background, glass-morphism cards, drag-and-drop upload
- ☁️ **Direct AWS S3 storage** — files stored in your private S3 bucket via `boto3`
- 📤 **Drag &amp; drop or click-to-browse** — natural file selection on desktop and mobile
- 📊 **Live progress bar** — real upload progress via `XMLHttpRequest`
- 🔗 **Public shareable links** — copy or open the returned S3 URL with one click
- 📱 **Responsive** — works smoothly on phones, tablets, and desktops
- ⚙️ **CORS-ready** — frontend can be opened from `file://` or any local server
- 🛡️ **Predictable error handling** — 413 for oversized files, 500 with details for S3 errors
- 🔐 **Secrets via `.env`** — credentials never live in source code

---

## 🧰 Tech Stack

| Layer     | Technology                     |
| --------- | ------------------------------ |
| Backend   | FastAPI (Python)               |
| Storage   | AWS S3                         |
| Frontend  | HTML, CSS, JavaScript (vanilla) |
| SDK       | boto3                          |
| Server    | Uvicorn (ASGI)                 |
| Config    | python-dotenv                  |

---

## 🖼️ Screenshots

> Add screenshots here once you have them.

```
docs/
├── screenshot-dashboard.png   <-- Main dashboard view
├── screenshot-upload.png      <-- Mid-upload progress bar
└── screenshot-success.png     <-- Success card with shareable link
```

---

## ⚙️ Installation

### Prerequisites

- Python 3.10 or newer (check with `python --version`)
- An AWS account with S3 access
- A modern browser (Chrome, Edge, Firefox, Safari)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/aws-s3-file-upload-system.git
cd aws-s3-file-upload-system/aws-file-upload
```

### 2. Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Configure your AWS credentials

Open `backend/.env` and replace the placeholder values:

```ini
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_REGION=ap-southeast-2
S3_BUCKET_NAME=your_bucket_name_here
```

> ⚠️ **Never commit `.env` to git.** Add it to `.gitignore`.

### 4. Start the backend

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

The API runs at **http://localhost:8001** and the interactive docs at **http://localhost:8001/docs**.

### 5. Open the frontend

Double-click `frontend/index.html` to open it in your browser, or use the **Live Server** extension in VS Code. The dashboard talks to the backend on port 8001 by default.

---

## ☁️ AWS Setup Guide (Summary)

1. **Create an AWS account** at [aws.amazon.com](https://aws.amazon.com/) (Free Tier is fine).
2. **Create an S3 bucket** in your preferred region (note the region — you'll need it).
   - Uncheck **Block all public access** so uploaded files can be read by URL.
3. **Apply a public-read bucket policy** so anyone with the link can view the file:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Sid": "PublicReadGetObject",
         "Effect": "Allow",
         "Principal": "*",
         "Action": "s3:GetObject",
         "Resource": "arn:aws:s3:::YOUR-BUCKET-NAME/*"
       }
     ]
   }
   ```
4. **Create an IAM user** named `s3-upload-user`, attach the `AmazonS3FullAccess` policy, then generate an access key for "Application running outside AWS".
5. **Paste the credentials** into `backend/.env` (Access Key ID, Secret, Region, Bucket name).

> 💡 **What is AWS IAM?** IAM (Identity and Access Management) is the AWS service that decides *who* can do *what* in your account. Instead of using your root login, you create a small user with only S3 permissions — so if those keys ever leak, the damage stays contained.

---

## 📡 API Reference

### `POST /upload`

Upload a single file to S3 and receive its public URL.

**Request**

| Field | Type   | Required | Description                                |
| ----- | ------ | -------- | ------------------------------------------ |
| file  | binary | Yes      | The file part of a `multipart/form-data` body |

**cURL example**

```bash
curl -X POST "http://localhost:8001/upload" \
     -F "file=@./photo.jpg"
```

**Successful Response — `200 OK`**

```json
{
  "url": "https://YOUR-BUCKET.s3.AWS-REGION.amazonaws.com/photo.jpg"
}
```

**Error Responses**

| Status | When it happens                               | Body                                                 |
| ------ | --------------------------------------------- | ---------------------------------------------------- |
| `422`  | Request had no `file` field                   | `{ "detail": [ ... validation error ... ] }`         |
| `413`  | File exceeds the 10 MB limit                  | `{ "detail": "File exceeds 10 MB limit" }`           |
| `500`  | The S3 client raised an error during upload   | `{ "detail": "Failed to upload file to S3: ..." }`   |

---

## 📁 Folder Structure

```
aws-file-upload/
├── backend/
│   ├── main.py              # FastAPI app + /upload endpoint
│   ├── requirements.txt     # Production deps: fastapi, uvicorn, boto3, ...
│   ├── requirements-dev.txt # Dev deps: pytest, hypothesis, httpx
│   ├── bucket_policy.json   # Sample S3 public-read bucket policy
│   ├── .env                 # Local AWS credentials (NOT committed)
│   └── tests/
│       ├── __init__.py
│       └── conftest.py      # Pytest fixtures (TestClient, S3 mocks)
├── frontend/
│   ├── index.html           # Dashboard UI (drag-and-drop, glass cards)
│   ├── package.json         # Vitest + jsdom + fast-check dev deps
│   ├── vitest.config.js
│   └── tests/
│       └── helpers/
│           └── loadPage.js  # JSDOM helper for tests
└── README.md                # You are here
```

---

## 👨‍💻 About the Developer

<div align="left">

**NAEEM ULLAH**
🎓 BS Information Technology &mdash; Class of 2027
🏫 Bahria University, Lahore Campus

**Areas of focus**

- ☁️ **AWS** &mdash; S3, IAM, EC2 fundamentals
- 🐍 **Python** &mdash; FastAPI, automation scripting
- 🌐 **Networking** &mdash; TCP/IP, routing, hands-on lab work
- 🔗 **APIs** &mdash; RESTful design, integration with cloud services

**Connect**

- 💼 LinkedIn: [`Add your LinkedIn URL`]
- 🐙 GitHub:  [`Add your GitHub URL`]
- 📧 Email:   [`Add your email`]

> *I love turning small ideas into full working systems &mdash; especially anything that touches the cloud. This project is part of my journey from networking student to cloud-savvy full-stack developer.*

</div>

---

## 📜 License

This project is licensed under the **MIT License** &mdash; you are free to use, modify, and distribute it for personal or commercial projects, with attribution.

```
MIT License

Copyright (c) 2026 NAEEM ULLAH

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.
```

---

<div align="center">

⭐ **If this project helped you, please consider giving it a star on GitHub!**

Made with ❤️ by **NAEEM ULLAH**

</div>
