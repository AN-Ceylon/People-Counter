# 🔴⚪ People Professional Counter - Auto Start Version

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Latest-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📋 Description

Real-time people counter using **YOLOv8** and **OpenCV**. Works on **CPU only** - no NVIDIA GPU required!

### ✨ Features

- ✅ Real-time person detection & counting
- ✅ Unique ID tracking for each person
- ✅ Peak concurrent people counter
- ✅ CSV logging & statistics
- ✅ CPU-optimized (no GPU needed)
- ✅ Easy controls (Reset/Save/Quit)

## 🛠️ Installation

### Requirements
- Python 3.8+
- Webcam or camera input
- 4GB RAM minimum

### Step 1: Clone Repository
```bash
git clone https://github.com/AN-Ceylon/diac-counter.git
cd diac-counter
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application
```bash
python src/diac_counter.py
```

## 🎮 Controls

Press these keys (click camera window first):

| Key | Action |
|-----|--------|
| **R** | Reset counter |
| **S** | Save statistics to CSV |
| **Q** | Quit application |

## 📊 Output

Results are saved to `data/logs/` as CSV files containing:
- Total unique people counted
- Peak concurrent people
- Session duration
- Frames processed
- Timestamp

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# Camera settings
CAMERA_INDEX = 0  # 0 for default webcam
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# Model & Detection
MODEL_NAME = "yolov8n.pt"  # nano model for CPU
CONFIDENCE = 0.5  # Detection confidence threshold

# Tracker settings
MIN_HITS = 5  # Detections before confirming person
TRACK_TIMEOUT = 2.0  # Seconds to track missing person
```

## 🚀 Advanced Features (Coming Soon)

- [ ] Web interface (Flask/Streamlit)
- [ ] IP camera support
- [ ] Multiple camera support
- [ ] Heat map visualization
- [ ] Docker support
- [ ] Kalman filter tracking

## 📈 Performance

- **FPS**: ~15-20 FPS on modern CPU (Intel i5/i7, AMD Ryzen 5/7)
- **Accuracy**: ~90% for standard conditions
- **Memory**: ~300-500MB RAM usage

## 🔧 Optimization Tips

For better performance on slower CPUs:

1. **Reduce input size**: Modify `CAMERA_WIDTH` and `CAMERA_HEIGHT` to 320x240
2. **Increase detection interval**: Set `DETECTION_EVERY_N_FRAMES = 3` or 4
3. **Use even smaller model**: Try `yolov8ns.pt` (segmentation nano)
4. **Reduce confidence**: Lower `CONFIDENCE` to 0.4

## 📝 License

MIT License - Feel free to use and modify!

## 👨‍💻 Author

Created by **AN-Ceylon**

## 📧 Support

For issues, suggestions, or improvements, open a GitHub issue!

---

**Happy Counting! 🎯📊**
