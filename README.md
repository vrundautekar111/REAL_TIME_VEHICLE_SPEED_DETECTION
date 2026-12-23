
# Smart Vehicle Speed Detection and Tracking System

An advanced computer vision project for highway traffic surveillance,
vehicle detection, multi-object tracking and speed estimation.

Real-Time Vehicle Speed Detection and Traffic Monitoring System is an AI-powered computer vision application developed using Python, YOLOv8, OpenCV, and Streamlit. It detects and tracks vehicles from uploaded traffic videos or live camera feeds, estimates vehicle speeds, counts vehicles, and identifies potential speed-limit violations.

The system uses deep learning-based object detection and object tracking to monitor traffic movements and generate useful traffic analytics through an interactive dashboard.

## Features    

- Real-time highway vehicle detection
- YOLOv8 object detection
- ByteTrack multi-object tracking
- Unique vehicle tracking IDs
- Car, motorcycle, bus and truck classification
- Pedestrian detection
- Vehicle counting
- Pedestrian counting
- Two-line vehicle speed estimation
- Overspeed violation detection
- Real-time speed analytics
- Speed distribution visualization
- Traffic monitoring dashboard
- CSV report export

## Technologies

- Python
- YOLOv8
- OpenCV
- ByteTrack
- Streamlit
- Plotly
- Pandas




## Download model

```powershell
python -c "from ultralytics import YOLO; import shutil; YOLO('yolov8n.pt'); shutil.copy('yolov8n.pt', 'models/yolov8n.pt')"
```

## Run application

```powershell
python main.py
```

Dashboard:

http://localhost:8501

## Speed Estimation

The system uses two virtual reference lines.

Speed = Distance / Time * 3.6

Actual speed estimation requires camera calibration,
known road-plane distance and correct crossing direction.

## Disclaimer

This is an educational computer vision prototype.
It is not a certified traffic enforcement system.

## Deployed Website
https://real-time-vehicle-speed-detection-1.onrender.com
