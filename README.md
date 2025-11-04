# 🪪 National ID Card Recognition System (Persian OCR)

This project implements a complete pipeline for automatic detection and text extraction from Iranian national ID cards.  
It combines deep learning–based object detection, OCR fine-tuning, and a user-friendly web interface.

## ✨ Features
- Dataset creation and augmentation using **Roboflow** (noise, brightness, and lighting variations)
- **Custom card detection model** trained in Google Colab, optimized by accuracy metrics
- **Preprocessing filters** (white balance, grayscale, and geometric alignment) for precise boundary detection
- **Text extraction using EasyOCR**, fine-tuned with 30,000+ synthetic images to improve Persian number recognition
- Modified **EasyOCR pipeline** to separate detection and recognition, enabling dynamic image enhancement
- **JSON output** containing recognized text, confidence scores, coordinates, and validation flags
- **Web interface** built with HTML + Docker for real-time analysis

## ⚙️ Technologies
- **Python**, **PyTorch**, **EasyOCR**
- **OpenCV**, **Roboflow**
- **Flask**, **HTML/CSS**
- **Docker**, **Google Colab**

## 🚀 How to Run
1. Clone the repository  
   ```bash
   git clone https://github.com/your-username/persian-idcard-ocr.git
