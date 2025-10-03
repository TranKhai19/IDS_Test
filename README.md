# CICIDS2017-IDS-Simulator: Real-time Intrusion Detection System (IDS)

**CICIDS2017-IDS-Simulator** là một hệ thống phát hiện xâm nhập mạng (Intrusion Detection System - IDS) dựa trên machine learning, sử dụng dataset **CICIDS-2017** để train mô hình **XGBoost**.

Hệ thống hỗ trợ:

* Capture traffic real-time từ card mạng bằng Scapy.
* Extract features tương tự CICIDS (Flow Duration, Packet Counts, Byte Lengths, v.v.).
* API FastAPI để predict attack (Benign, DoS, DDoS, Web Attack, v.v.).
* Real-time alerts với độ trễ <3 giây qua WebSockets.
* Web dashboard đơn giản để hiển thị alerts (HTML + JS).

Dự án mở rộng từ repo gốc **Greatmax-07/CICIDS2017-IDS-Simulator**, tập trung vào real-time deployment trên Windows/WSL.
Mô hình đạt accuracy ~99% trên test set (multi-class classification).

**Tác giả:** [Tên bạn]
**Ngày tạo:** October 03, 2025
**Phiên bản:** 1.0.0

---

## Features

* Train XGBoost với SMOTE cho imbalance data.
* Async packet capture và feature extraction (độ trễ <1s).
* REST API cho prediction và WebSocket cho push alerts.
* Dashboard real-time với beep sound và latency monitoring.
* Hỗ trợ simulate attack bằng hping3.

---

## Requirements

* **OS:** Windows 11 (WSL2 Ubuntu 22.04 LTS khuyến nghị) hoặc Linux native.
* **Python:** 3.10+ (venv hoặc Anaconda).
* **Dependencies:**

  * `numpy, pandas, scikit-learn, xgboost, imbalanced-learn, joblib`
  * `scapy, fastapi, uvicorn, aiohttp, websockets`
* **Hệ thống:** tcpdump, hping3 (cho test traffic).
* **Dataset:** CICIDS-2017 (~393MB, tải tự động).

---

## Installation

### 1. Setup WSL2 (Khuyến nghị cho Windows)

```bash
wsl --install -d Ubuntu-22.04
sudo apt update && sudo apt upgrade -y
sudo apt install python3-pip git tcpdump hping3 wget -y
```

### 2. Tạo Environment Python

```bash
python3 -m venv ids_env
source ids_env/bin/activate   # Linux/WSL
# Windows: ids_env\Scripts\activate.bat

pip install --upgrade pip
pip install numpy pandas scikit-learn xgboost imbalanced-learn joblib scapy fastapi uvicorn aiohttp websockets
```

### 3. Clone Repo và Tải Dataset

```bash
git clone https://github.com/Greatmax-07/CICIDS2017-IDS-Simulator.git
cd CICIDS2017-IDS-Simulator
mkdir -p data
wget "https://docs.google.com/spreadsheets/d/1DYT9haevZg3vLJu14RSE7lHSp0czjtzk/export?exportFormat=xlsx&format=xlsx&id=1DYT9haevZg3vLJu14RSE7lHSp0czjtzk" -O data/feature_selected_dataset.xlsx
```

*(Nếu `wget` lỗi, tải thủ công từ Google Sheets và copy vào thư mục `data/`.)*

### 4. Train Mô Hình

```bash
python3 codes/data_cleaning.py    # Tạo cleaned_dataset.csv
python3 codes/model_training.py   # Train XGBoost, tạo outputs/xgb_model.pkl
python3 codes/model_testing.py    # Test (accuracy ~99%)
```

---

## Usage

### 1. Chạy API Server

```bash
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload
```

Truy cập docs tại: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. Chạy Capture Traffic (Real-time)

```bash
sudo python3 capture_to_api.py
```

* Interface mặc định: `eth0` (kiểm tra bằng `ip addr show`).
* Log ví dụ:

  ```
  Captured packet...
  ALERT: DoS Hulk (Confidence: 0.85) - Latency: 1.2s
  ```

### 3. Mở Dashboard Web

* Mở `web/index.html` trong browser.
* Kết nối WebSocket tự động, hiển thị alerts với beep sound.
* Chỉ alert nếu confidence >0.7 và không phải Benign.

### 4. Test Hệ Thống

* Tạo traffic bình thường:

  ```bash
  ping google.com
  ```
* Simulate attack:

  ```bash
  sudo hping3 --flood -S 8.8.8.8
  ```
* Monitor latency trong log và dashboard (<3s).

---

## Project Structure

```
CICIDS2017-IDS-Simulator/
├── codes/                 # Code gốc repo (data_cleaning.py, model_training.py, etc.)
├── data/                  # Dataset xlsx và cleaned csv
├── outputs/               # Mô hình pkl (xgb_model.pkl, training_columns.pkl)
├── web/                   # Dashboard (index.html)
├── api_server.py          # FastAPI server
├── capture_to_api.py      # Scapy capture + async predict
└── README.md              # This file
```

---

## Troubleshooting

* **Scapy "No libpcap"**: Trên Windows native, cài [Npcap](https://npcap.com). Trong WSL, dùng `sudo`.
* **Interface không tìm thấy**: Chạy `ip addr show` để confirm `eth0` hoặc thay trong code.
* **Dataset tải lỗi**: Tải thủ công và copy qua `/mnt/c/`.
* **Latency cao**: Giảm aggregate time (`sleep(0.5)`) hoặc dùng CICFlowMeter cho features chính xác hơn.
* **WebSocket không connect**: Kiểm tra firewall Windows (allow port 8000).

---

## Contributing

Fork repo, tạo branch, submit PR với mô tả thay đổi. Cảm ơn đóng góp!

---

## License

MIT License - xem LICENSE file.

---

## References

* Dataset: [CICIDS-2017](https://www.unb.ca/cic/datasets/ids-2017.html)
* Repo gốc: [Greatmax-07/CICIDS2017-IDS-Simulator](https://github.com/Greatmax-07/CICIDS2017-IDS-Simulator)

---

📧 Liên hệ:
🚀 Happy detecting!
