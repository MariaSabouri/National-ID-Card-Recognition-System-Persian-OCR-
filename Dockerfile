# Use a small base image
FROM python:3.12-slim

# Faster Python, cleaner containers
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    EASYOCR_MODULE_PATH=/app/.EasyOCR

# Set workdir early
WORKDIR /app

# 1) Install only minimal OS deps you actually need.
#    (No libGL required since we use opencv-python-headless)
#    If your app needs fonts/locale/etc, add them here.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# 2) Leverage cache: copy just requirements first
# COPY requirements.txt ./requirements.txt

# 3) Install deps with compatible versions
#    - First install PyTorch CPU-only from the special index
#    - Then install other packages from regular PyPI (excluding torch/torchvision)
RUN python -m pip install --upgrade pip && \
    pip install --index-url https://download.pytorch.org/whl/cpu torch==2.5.1+cpu torchvision==0.20.1+cpu && \
    pip install numpy==1.26.2 onnx==1.19.0 onnxruntime==1.23.0 packaging==25.0 pathlib2==2.3.7.post1 && \
    pip install Pillow==11.3.0 pyclipper==1.3.0.post6 pytesseract==0.3.13 PyYAML==6.0.3 && \
    pip install scipy==1.16.2 setuptools==80.9.0 Shapely==2.1.2 six==1.16.0 ultralytics==8.3.151 && \
    pip install scikit-image python-bidi opencv-python-headless flask
    # pip install scikit-image python-bidi easyocr opencv-python-headless

# 4) Copy the rest of your code
COPY . .

# 5) Make your package importable
ENV PYTHONPATH=/app

# 6) Default command
# CMD ["python", "card_detection_5.py"]
CMD ["python", "camera.py"]
