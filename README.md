# 🇮🇳 Aadhaar Trends Analyzer

An advanced AI-powered data analysis platform for exploring Aadhaar enrollment and update trends across India. Features a modern ChatGPT-like interface with interactive visualizations and India map animations.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![Gemini](https://img.shields.io/badge/AI-Gemini-orange.svg)

## 🌟 Features

- 🤖 **AI-Powered Chat Interface** - ChatGPT-like UI powered by Google Gemini AI
- 📊 **Advanced Visualizations** - Seaborn, Matplotlib, and Plotly charts
- 🗺️ **Interactive India Maps** - State-wise choropleth maps with animations
- 📈 **Trend Analysis** - 8 pre-identified trending patterns
- ⚡ **Smart Caching** - Fast data processing with intelligent caching
- 🎨 **Premium UI** - Modern glassmorphism design with smooth animations
- 📱 **Responsive** - Works on desktop, tablet, and mobile

## 📁 Dataset

The project analyzes **~5 million Aadhaar records** across three datasets:

- **Biometric Data** (1.8M records) - Biometric updates by age group and location
- **Demographic Data** (2M records) - Demographic updates by age group and location
- **Enrolment Data** (1M records) - New enrollments by age group and location

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. **Clone or navigate to the project**
   ```bash
   cd C:\Users\HP\Desktop\IEEE\aadhaar_trends_app
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   copy .env.example .env
   ```
   
   Edit `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

### Running the Application

1. **Start the server**
   ```bash
   cd backend
   python app.py
   ```

2. **Open in browser**
   ```
   http://localhost:5000
   ```

3. **Wait for data loading** (first run takes 2-5 minutes)

4. **Start exploring!**
   - Click on suggested trends above the search bar
   - Ask questions like "Show top 10 states by enrollment"
   - Compare states, view maps, analyze trends

## 💡 Usage Examples

### Query Examples

```
"Show me the top 10 states by enrollment"
"Compare Maharashtra and Karnataka"
"Display enrollment trends by month"
"Show India map of enrollment distribution"
"Analyze age group patterns across states"
"What are the district hotspots?"
```

### API Endpoints

- `GET /api/health` - Health check
- `POST /api/init` - Initialize data
- `GET /api/trends` - Get suggested trends
- `POST /api/chat` - Send chat message
- `POST /api/visualize` - Generate visualization
- `GET /api/images/<filename>` - Serve visualization

## 🔧 Configuration

Edit `backend/config.py` to customize:

- **Data paths** - Location of CSV files
- **Cache settings** - Enable/disable caching
- **Visualization settings** - DPI, figure size, color palette
- **Server settings** - Port, debug mode

## 📊 Available Visualizations

1. **Bar Charts** - Top states, districts comparison
2. **Line Charts** - Monthly/yearly trends
3. **Heatmaps** - State-metric matrices
4. **India Choropleth Maps** - Geographic distributions
5. **Age Distribution Charts** - Stacked bar charts
6. **Comparison Charts** - Side-by-side state comparisons

## 🗺️ Suggested Trends

The app automatically identifies and displays 8 trending patterns:

1. 📈 Top 5 States by Enrollment Growth
2. 👥 Age Group Distribution Patterns
3. 📍 District-wise Adoption Hotspots
4. ⏱️ Monthly Enrollment Trends
5. 🔄 Biometric vs Demographic Updates
6. 📊 State-wise Comparison
7. 🗺️ Geographic Distribution Heatmap
8. 🎯 Pincode-level Concentration

## 🛠️ Technology Stack

### Backend
- **Flask** - Web framework
- **Pandas** - Data processing
- **NumPy** - Numerical computations
- **Seaborn** - Statistical visualizations
- **Matplotlib** - Chart generation
- **Plotly** - Interactive maps
- **Google Gemini AI** - Natural language processing

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling (Glassmorphism, animations)
- **JavaScript (Vanilla)** - Dynamic functionality
- **Google Fonts** - Inter & Poppins

## 📂 Project Structure

```
aadhaar_trends_app/
├── backend/
│   ├── app.py                    # Flask server
│   ├── config.py                 # Configuration
│   ├── data_processor.py         # Data loading & processing
│   ├── trend_analyzer.py         # Trend detection
│   ├── gemini_integration.py     # AI integration
│   └── visualization_engine.py   # Chart generation
├── frontend/
│   ├── index.html                # Main UI
│   ├── styles.css                # Styling
│   └── app.js                    # Frontend logic
├── static/
│   └── images/                   # Generated charts
├── cache/                        # Cached data (auto-generated)
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment template
└── README.md                     # This file
```

## 🐛 Troubleshooting

### Data Loading Issues
- **Symptom**: "Data not loaded" error
- **Solution**: Ensure CSV files are in correct directories (see `config.py`)

### Gemini API Errors
- **Symptom**: "AI analysis unavailable"
- **Solution**: Check `.env` file has valid `GEMINI_API_KEY`

### Visualization Not Displaying
- **Symptom**: Blank charts
- **Solution**: Check `static/images/` directory permissions

### Performance Issues
- **Symptom**: Slow responses
- **Solution**: Enable caching in `.env`: `CACHE_ENABLED=true`

## 📝 License

This project is developed for educational and research purposes.

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📧 Support

For issues or questions, please create an issue in the repository.

## 🙏 Acknowledgments

- **Google Gemini AI** for intelligent query processing
- **Plotly** for interactive India maps
- **Seaborn** for beautiful statistical visualizations
- **Flask** for the robust web framework

---

**Built with ❤️ for analyzing Aadhaar trends across India**
