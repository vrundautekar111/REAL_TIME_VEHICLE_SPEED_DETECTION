
# Smart Vehicle Speed Detection and Tracking System

An advanced computer vision project for highway traffic surveillance,
vehicle detection, multi-object tracking and speed estimation.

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

## Project Structure

```text
REAL_TIME_VEHICLE_SPEED_DETECTION/
├── app/
├── src/
├── config/
├── data/
├── models/
├── reports/
├── assets/
├── requirements.txt
├── main.py
└── README.md
```

## Installation

Create an environment using Python 3.11 or 3.12:

```powershell
py -3.11 -m venv .venv
```

Activate:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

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
