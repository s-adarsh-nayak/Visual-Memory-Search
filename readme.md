# 🔍 Visual Memory Search Pro

AI-powered screenshot search engine using natural language queries with OCR, YOLO, BLIP, and Gemini AI.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![AI](https://img.shields.io/badge/AI-OCR%20%7C%20YOLO%20%7C%20BLIP%20%7C%20Gemini-orange) ![GUI](https://img.shields.io/badge/Interface-Tkinter-green)

## 🌟 Features
- **Natural Language Search**: Find screenshots using phrases like "error message with red background"
- **Multi-AI Analysis**: OCR text extraction, object detection, visual descriptions, scene understanding
- **Modern GUI**: Real-time status dashboard and progress tracking
- **Fast Results**: Semantic similarity search with confidence scoring

## 🚀 Quick Setup

### Prerequisites
- Python 3.8+, Windows 10/11, 4GB+ RAM, Internet connection

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Install Tesseract OCR
# Download: https://github.com/UB-Mannheim/tesseract/wiki

# Setup environment
copy env_example.txt .env
# Edit .env file and add your Gemini API key
# Get API key: https://makersuite.google.com/app/apikey
```

### Run Application
```bash
python main.py
```

## 📂 Project Structure
```
Visual Memory Search/
├── main.py                 # Application entry point
├── config.py              # Configuration and dependency setup
├── search_engine.py       # AI search engine core logic
├── gui.py                 # GUI interface components
├── results_display.py     # Results formatting and display
├── requirements.txt       # Python dependencies
├── env_example.txt        # Environment configuration template
└── .env                   # Your API keys (create this file)
```

## 🎯 Usage
1. **Check Status**: Ensure all AI components show ✅
2. **Select Folder**: Browse and select screenshot directory
3. **Index Images**: Click "🔄 Index Images" (first run downloads ~1.5GB models)
4. **Search**: Enter natural language queries

## 🔍 Example Searches
```
"blue button"              → UI elements with blue styling
"python error traceback"   → Development error messages  
"login screen"             → Authentication interfaces
"VS Code dark theme"       → IDE screenshots
"database connection"      → DB-related screens
```

## 📊 AI Models
| Component | Model | Purpose | Size |
|-----------|-------|---------|------|
| OCR | Tesseract 5.x | Text extraction | ~50MB |
| Objects | YOLOv8n | Object detection | ~6MB |
| Visual | BLIP-base | Image descriptions | ~990MB |
| Analysis | Gemini 2.0 | Scene understanding | API |
| Search | MiniLM-L6-v2 | Semantic matching | ~90MB |

## 🛠️ Troubleshooting
- **OCR not working**: Install Tesseract, add to PATH
- **YOLO download fails**: Check internet, clear `~/.ultralytics` cache
- **Gemini errors**: Verify API key in .env file
- **Memory issues**: Close other apps, use smaller models
- **GUI freezing**: Wait for model downloads to complete

## 🔧 Development

### File Descriptions
- **`main.py`**: Application launcher with error handling
- **`config.py`**: Environment setup and dependency management
- **`search_engine.py`**: Core AI functionality and search algorithms
- **`gui.py`**: Tkinter interface and user interactions
- **`results_display.py`**: Search results formatting and display logic

### Adding New Features
- **New AI models**: Extend `search_engine.py`
- **GUI enhancements**: Modify `gui.py`
- **Custom result formats**: Update `results_display.py`
- **Configuration options**: Add to `config.py`

## 🤝 Contributing
```bash
git clone https://github.com/your-repo/visual-memory-search.git
pip install -r requirements.txt
# Follow PEP 8, add tests, submit PR
```

## 📄 License
MIT License - Built with ❤️ using Python and cutting-edge AI models

---
*Transform your screenshot chaos into searchable memories with AI!*
