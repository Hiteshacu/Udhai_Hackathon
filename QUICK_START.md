# 🚀 Quick Start Guide - Aadhaar Trends Analyzer

## First Time Setup (5 minutes)

### 1. Configure API Key
Open the `.env` file and add your Gemini API key:
```
GEMINI_API_KEY=your_api_key_here
```

Get your API key here: https://makersuite.google.com/app/apikey

### 2. Start the Server

**Option A - Double Click (Easiest)**
- Double-click `start_server.bat` (Windows)

**Option B - Command Line**
```bash
cd C:\Users\HP\Desktop\IEEE\aadhaar_trends_app
.\venv\Scripts\activate
python backend\app.py
```

### 3. Open in Browser
Navigate to: **http://localhost:5000**

### 4. Wait for Data Loading
First run takes 2-5 minutes to load ~5 million records.
Subsequent runs are instant (cached).

---

## Using the Application

### Trending Insights (Above Search Bar)
Click any of the 8 pre-identified trends:
- 📈 Top States by Growth
- 👥 Age Group Distribution  
- 📍 District Hotspots
- ⏱️ Monthly Trends
- 🔄 Bio vs Demo Updates
- 📊 State Comparison
- 🗺️ Geographic Heatmap
- 🎯 Pincode Analysis

### Natural Language Queries
Type questions like:
- "Show top 10 states by enrollment"
- "Compare Maharashtra and Karnataka"
- "Display enrollment trends by month"
- "Show India map of enrollment"
- "Analyze age group patterns"

### Keyboard Shortcuts
- **Enter** = Send message
- **Shift + Enter** = New line
- **Click trend chip** = Instant visualization

---

## Project Structure

```
aadhaar_trends_app/
├── backend/           # Python Flask API
├── frontend/          # HTML/CSS/JS UI
├── static/images/     # Generated charts
├── cache/             # Processed data
├── venv/              # Python environment
├── .env               # ⚠️ ADD YOUR API KEY HERE
└── start_server.bat   # 🚀 CLICK TO START
```

---

## Troubleshooting

### "Data not loaded" error
- Check that CSV files are in `api_data_aadhar_*` folders
- Wait for initialization (2-5 min first run)

### "AI analysis unavailable"
- Verify `.env` has valid `GEMINI_API_KEY`
- Check internet connection

### Charts not showing
- Check `static/images/` folder exists
- Ensure server is running

### Server won't start
- Activate venv: `.\venv\Scripts\activate`
- Check dependencies: `pip list`

---

## Quick Commands

### Activate Virtual Environment
```bash
.\venv\Scripts\activate
```

### Install/Update Dependencies
```bash
pip install -r requirements.txt
```

### Check Server Status
```bash
curl http://localhost:5000/api/health
```

### View Logs
Watch the terminal where server is running

---

## Example Queries to Try

1. **State Rankings**
   - "Which are the top 5 states?"
   - "Show me states with lowest enrollment"

2. **Comparisons**
   - "Compare Tamil Nadu and Kerala"
   - "Show biometric vs demographic updates"

3. **Trends**
   - "What's the enrollment trend?"
   - "Show growth over time"

4. **Geographic**
   - "Show India map"
   - "Which districts are hotspots?"

5. **Demographics**
   - "Age group distribution"
   - "Enrollment by age"

---

## Features at a Glance

✅ **AI-Powered** - Gemini understands natural language  
✅ **Interactive Maps** - State-wise India choropleth  
✅ **Rich Charts** - Bar, line, heatmap, stacked  
✅ **Smart Caching** - Fast subsequent loads  
✅ **Modern UI** - ChatGPT-like interface  
✅ **Responsive** - Works on mobile & desktop  

---

## Support

- 📖 **Full Documentation**: See [README.md](file:///C:/Users/HP/Desktop/IEEE/aadhaar_trends_app/README.md)
- 📝 **Detailed Walkthrough**: See walkthrough artifact
- 🐛 **Issues**: Check console logs in browser (F12)

---

## Next Steps

1. Add your API key to `.env`
2. Run `start_server.bat`
3. Open http://localhost:5000
4. Click a trend chip or type a query
5. Explore India's Aadhaar data! 🇮🇳

**Happy Analyzing! 📊**
