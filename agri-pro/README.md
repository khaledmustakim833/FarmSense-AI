# 🌾 Edge-Agri Pro
### World-Class AI Agricultural Advisory Platform

> বাংলাদেশের কৃষকদের জন্য | 孟加拉国农民 | Bangladesh Farmers

[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Gemini](https://img.shields.io/badge/Gemini_AI-4285F4?logo=google&logoColor=white)](https://makersuite.google.com)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-00FFFF?logo=yolo&logoColor=black)](https://ultralytics.com)
[![Python](https://img.shields.io/badge/Python_3.11-blue?logo=python)](https://python.org)

---

## ✨ Features

| Feature | Tech | Status |
|---------|------|--------|
| 💬 AI Chatbot | Gemini 1.5 Flash | ✅ |
| 🖼️ Image Analysis | Gemini Vision | ✅ |
| 🎤 Voice Input | Web Speech API | ✅ |
| 🔬 Disease Detection | YOLOv8 + Gemini fallback | ✅ |
| 🌐 3 Languages | বাংলা / 中文 / English | ✅ |
| 📊 Market Prices | SQLite (admin editable) | ✅ |
| 🗓️ Crop Calendar | Boro/Aman/Aus | ✅ |
| 🌤️ Weather Widget | District-based | ✅ |
| 👨‍🌾 Farmer Login | No password | ✅ |
| 🔐 Admin Panel | Full CRUD | ✅ |
| 📱 Mobile Responsive | CSS responsive | ✅ |
| 📶 Offline Fallback | RAG + SQLite | ✅ |

---

## 🚀 Deploy to Streamlit Cloud (Free)

### Step 1: Fork & Push to GitHub
```bash
git clone https://github.com/YOUR_USERNAME/edge-agri-pro.git
cd edge-agri-pro
git add .
git commit -m "Initial commit"
git push origin main
```

### Step 2: Deploy on Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click **"New app"**
3. Select your GitHub repo
4. Main file: `app.py`
5. Click **Deploy**

### Step 3: Add Gemini API Key
1. In Streamlit Cloud dashboard → **Settings** → **Secrets**
2. Add:
```toml
GEMINI_API_KEY = "your-key-here"
```
3. Get free key: [makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)

---

## 🔬 YOLOv8 Model (Optional)

App works **without** YOLOv8 model — uses Gemini Vision as fallback.

To add YOLOv8:
1. Download/train PlantVillage model: `plant_disease.pt`
2. Place in `/models/plant_disease.pt`
3. Redeploy

```bash
# Train your own (optional):
pip install ultralytics
yolo classify train data=PlantVillage epochs=50 imgsz=224 model=yolov8n-cls.pt
```

---

## 🏗️ Project Structure

```
edge-agri-pro/
├── app.py                    # Main app
├── requirements.txt          # Python dependencies
├── packages.txt              # System dependencies (Streamlit Cloud)
├── .streamlit/
│   ├── config.toml           # Theme config
│   └── secrets.toml.example  # Secrets template
├── utils/
│   ├── database.py           # SQLite + all DB operations
│   ├── gemini_engine.py      # Gemini API + RAG chatbot
│   ├── yolo_detector.py      # YOLOv8 disease detection
│   └── data_utils.py        # Weather, calendar, market helpers
├── data/
│   └── agri_pro.db           # Auto-created SQLite database
└── models/
    └── plant_disease.pt      # YOLOv8 model (add manually)
```

---

## 🔐 Admin Access

| Username | Password |
|----------|----------|
| `admin` | `admin123` |

**Admin features:**
- 📊 Dashboard with live stats
- 👨‍🌾 Farmer session logs
- 💬 Chat history viewer
- 🔬 Detection logs
- 📚 Knowledge base CRUD (Add/Edit/Delete/Bulk Import)
- 📈 Market price management
- ⚙️ Admin user management
- 🔑 API key configuration guide

---

## 📞 Agricultural Helpline
**16123** — Mon–Fri | 8AM–5PM | Free

---

## 📄 License: MIT
