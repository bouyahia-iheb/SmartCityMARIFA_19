# 🚦 Smart Traffic AI — Real-Time Streaming & Inference Pipeline

Our project focuses on developing an end-to-end architecture for real-time video stream ingestion, processing, and analysis. The main objective is to optimize traffic light orchestration based on Computer Vision model inferences.

## 🌟 Architecture & Data Flow

The system relies on a real-time data pipeline capable of processing edge camera streams and performing on-the-fly inferences.

### 1. Data Ingestion & Streaming
* **Data Sources**: Continuous video streams (RTSP/Webcams) representing road traffic.
* **Real-Time Feature Extraction**: We leverage object detection models (Computer Vision) to extract traffic volume, vehicle classification (car, truck, bus, ambulance), and density metrics in real-time.

### 2. Real-Time Analytics & Orchestration
The extracted metadata is processed by our orchestration engine:
* **Adaptive Algorithm**: Dynamically adjusts traffic light durations based on the calculated traffic load (load balancing across intersections).
* **Priority Routing**: Detects critical anomalies or events (e.g., Ambulances). The system triggers an *override* of standard rules to create a green corridor, minimizing crossing latency for emergency vehicles.

### 3. Data Quality, Monitoring & Alerting
The system captures and logs traffic metrics to enable:
* The creation of observability dashboards.
* Drift and anomaly detection (accidents, fire outbreaks, smoke) triggering alerts via our Telegram Agent (Webhook / Push API).
* Predictive analysis for peak congestion forecasting.

## 🧠 MLOps & Model Training Pipeline

> **Data & ML Engineering Note:** The training of our detection models (specifically the fire and smoke detection model) was executed in **Google Colab (Notebooks)** environments. We implemented a **Fine-Tuning** (Transfer Learning) pipeline on the YOLOv8 architecture to adapt the model weights to our specific datasets, thereby optimizing the trade-off between accuracy and inference latency (throughput).

## 🛠️ Data Stack
* **Computer Vision / Inference:** Python, OpenCV, YOLOv8 (Ultralytics)
* **Backend / Streaming API:** Python, FastAPI, Uvicorn (WebSockets for bidirectional streaming and real-time feature delivery)
* **Data Storage:** PostgreSQL (Structured/Relational data) / MongoDB (Document store / Event logs)
* **Frontend / Data Visualization:** React / Next.js / Three.js (Dashboards and 3D simulation rendering)

## 🚀 Deployment & Execution

**1. Launch the Backend Pipeline (Inference Engine & API):**
```bash
cd backend
source venv/bin/activate
python -m uvicorn main:combined_app --host 0.0.0.0 --port 8000 --reload
```

**2. Launch the Data Visualization Interface (Frontend):**
```bash
cd frontend
npm install
npm run dev
```

---
*This project demonstrates how ingesting unstructured data (video) and transforming it into actionable insights via AI can optimize the infrastructure of a Smart City.*
