# 📍 Local Business Finder
### A Python Advanced Class Project by Samuel Glory

---

## 📌 Project Overview
Local Business Finder is a Python application that helps users discover nearby businesses
based on their current location. It automatically detects where you are and lets you search
for restaurants, hospitals, banks, hotels, and more.

The project comes in two versions:
- **Tkinter Version** — A desktop GUI app (required by facilitator)
- **Streamlit Version** — A modern web-based interface

---

## 🌍 API Used — Overpass API (OpenStreetMap)
This project uses the **Overpass API** which provides access to OpenStreetMap data.

| Detail | Info |
|--------|------|
| API Name | Overpass API |
| Provider | OpenStreetMap |
| Endpoint | https://overpass-api.de/api/interpreter |
| Cost | 100% Free |
| API Key | Not required |
| Data Format | JSON |

> **Note:** This project was originally designed to use the Google Places API.
> However, due to billing restrictions (card verification required),
> the Overpass API was used as a professional alternative.
> Both are real REST APIs that return JSON data — the programming concepts are identical.

---

## 🛠️ Technologies Used
| Technology        | Purpose                                      |
|-------------------|----------------------------------------------|
| Python 3.x        | Core programming language                    |
| Tkinter           | Desktop GUI framework (built into Python)    |
| Streamlit         | Web-based UI framework                       |
| Overpass API      | Fetching nearby business data (OpenStreetMap)|
| ip-api.com        | Free IP-based location detection             |
| Requests library  | Making HTTP API calls                        |
| Threading         | Prevents app from freezing during API calls  |
| Webbrowser module | Opening Google Maps directions in browser    |

---

## ✨ Features
- 📡 **Auto location detection** — detects your city automatically using your IP address
- 🔍 **14 business categories** — restaurants, hospitals, banks, hotels, gyms, and more
- 📍 **Address display** — shows the address of each business
- 📞 **Phone numbers** — shows contact numbers where available
- 🗺️ **One-click directions** — opens Google Maps with directions from your location
- 🌐 **Website links** — links to business websites where available
- 📏 **Adjustable search radius** — search from 500m up to 50km
- 🔄 **Re-detect location** — refresh your location anytime
- ⚡ **Threaded API calls** — app never freezes while searching
- 🛡️ **Error handling** — catches bad internet, API errors, invalid input

---

## 📁 Project Structure
```
LocalBusinessFinder/
│
├── tkinter_app.py       # Desktop GUI version (Tkinter)
├── streamlit_app.py     # Web version (Streamlit)
├── requirements.txt     # Python packages to install
└── README.md            # This file
```

---

## ⚙️ Installation & Setup

### Step 1 — Make sure Python is installed
```bash
python --version
```
You need Python 3.7 or higher.

### Step 2 — Install required packages
```bash
pip install -r requirements.txt
```

---

## ▶️ How to Run

### Run the Tkinter Desktop App (for facilitator):
```bash
python tkinter_app.py
```

### Run the Streamlit Web App:
```bash
streamlit run streamlit_app.py
```
Then open: **http://localhost:8501**

---

## 🖥️ How to Use the App
1. Launch the app — it **automatically detects your location**
2. Select a **business category** from the dropdown
3. Set your preferred **search radius** in meters
4. Click **Search**
5. Browse results — each card shows name, address, phone number
6. Click **Get Directions** to open Google Maps navigation

---

## ⚠️ Troubleshooting

| Problem | Solution |
|--------|----------|
| Location not detected | Check internet and click Re-detect |
| No results found | Increase the search radius |
| Streamlit not found | Run `pip install streamlit` |
| Search takes long | Normal — API can take up to 10 seconds |

---

## 👨‍💻 Developer
**Name:** Samuel Glory
**ID:** 5403-0585-4832
**Country:** Nigeria
**Course:** Python Advanced
