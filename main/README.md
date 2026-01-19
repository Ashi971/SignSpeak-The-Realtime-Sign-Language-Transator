# 🤟 SignSpeak — Real‑Time Indian Sign Language Translator

SignSpeak is a **real‑time Indian Sign Language (ISL) to Text & Speech translation system** designed to bridge the communication gap between the hearing‑impaired and non‑signers. The project uses **computer vision and deep learning** to recognize ISL gestures from live video and convert them into **readable text and natural speech**.

This repository represents an **academic + social impact project**, built with scalability in mind — starting as a **web application** and designed to be extendable to **desktop and real‑time communication systems**.

---

## 🌟 Key Features

* 🎥 **Real‑time sign recognition** using webcam/video stream
* 🖐️ **Indian Sign Language (ISL) support**
* 🧠 Deep learning–based gesture classification
* 🔊 Converts recognized signs into **text and speech**
* 🌐 Web‑based architecture (backend + frontend)
* 🔁 Designed for **bidirectional communication** (future scope)

---

## 🧠 How It Works (High‑Level Flow)

1. **Video Capture** – Live video is captured from a webcam
2. **Landmark Detection** – MediaPipe extracts hand & pose landmarks
3. **Feature Extraction** – Landmarks are converted into numerical features
4. **Model Prediction** – A trained deep learning model predicts the sign
5. **Output Generation** – Predicted sign is displayed as text and spoken using TTS

---

## 🛠️ Tech Stack

### 👨‍💻 Backend

* Python
* OpenCV
* MediaPipe
* TensorFlow / Keras
* NumPy
* Text‑to‑Speech (TTS)
* WebSockets / Socket Programming (for real‑time communication)

### 🌐 Frontend

* HTML
* CSS
* JavaScript
* WebRTC (for real‑time video streaming – optional/future)

---

## 📁 Project Structure

```
SignSpeak/
│
├── backend/
│   ├── models/              # Trained deep learning models (.h5)
│   ├── utils/               # Helper & preprocessing scripts
│   ├── train_model.py       # Model training pipeline
│   ├── predict.py           # Real‑time prediction logic
│   ├── ws_server.py         # WebSocket server (real‑time communication)
│   └── requirements.txt     # Backend dependencies
│
├── frontend/
│   ├── index.html           # Main UI
│   ├── style.css            # Styling
│   └── script.js            # Client‑side logic
│
├── dataset/                 # ISL dataset (not included due to size)
├── README.md
└── .gitignore
```

---

## 🚀 Getting Started

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/your‑username/SignSpeak.git
cd SignSpeak
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux / macOS)
source venv/bin/activate
```

---

### 3️⃣ Install Dependencies

```bash
pip install -r backend/requirements.txt
```

---

### 4️⃣ Run the Application

```bash
cd backend
python predict.py
```

Make sure your **webcam is connected** before running.

---

## 📊 Model Details

* **Input**: MediaPipe hand + pose landmarks
* **Features per frame**: 225
* **Sequence length**: 45 frames
* **Architecture**:

  * Conv‑LSTM / LSTM / GRU (configurable)
* **Dataset**: Indian Sign Language (ISL) dataset

> ⚠️ Trained model files are not included due to size constraints.

---

## 🎯 Use Cases

* Assisting hearing‑impaired individuals in daily communication
* Educational tool for learning ISL
* Real‑time accessibility systems
* Research in Human‑Computer Interaction (HCI)

---

## 🔮 Future Enhancements

* 🔁 **Bidirectional translation** (Speech/Text → Sign)
* 📞 **Video call integration** using WebRTC
* 🌍 **Multilingual speech output**
* 🖥️ Desktop application support
* 📱 Mobile app version

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a new branch (`feature/your‑feature`)
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

---

## 📜 License

This project is licensed under the **MIT License**.

---

## 👨‍🎓 Author

**Ashique Ashi**
B.Tech — Computer Science & Business Studies
Passionate about **AI for social good**, accessibility, and real‑time systems.

---

## ⭐ Acknowledgements

* MediaPipe by Google
* TensorFlow & Keras
* OpenCV Community
* ISL Research Contributors

---

> *SignSpeak aims to make communication inclusive — because language should never be a barrier.*
