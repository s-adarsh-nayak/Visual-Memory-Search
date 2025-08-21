# Visual Memory Search - Configuration and Dependencies
import os
import warnings
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['GRPC_VERBOSITY'] = 'ERROR'
os.environ['ABSL_LOGGING_LEVEL'] = '3'

# Configure Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    print("Warning: GEMINI_API_KEY not found in environment variables!")
    print("Please create a .env file with your API key or set the environment variable.")
else:
    genai.configure(api_key=GEMINI_API_KEY)

def setup_dependencies():
    """Check and setup all AI dependencies"""
    global pytesseract, BlipProcessor, BlipForConditionalGeneration, SentenceTransformer, util, torch, YOLO
    
    components = {
        'OCR': False,
        'BLIP': False,
        'SentenceTransformers': False,
        'Gemini': False,
        'YOLO': False
    }
    
    # OCR Setup
    try:
        import pytesseract
        import shutil
        # Check if tesseract is in PATH
        tesseract_path = shutil.which("tesseract")
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
            components['OCR'] = True
        else:
            # Common Windows installation paths
            possible_paths = [
                r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
                r'C:\Users\{}\AppData\Local\Tesseract-OCR\tesseract.exe'.format(os.getenv('USERNAME', 'User'))
            ]
            for path in possible_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    components['OCR'] = True
                    break
        
        # Test OCR to make sure it works
        if components['OCR']:
            try:
                from PIL import Image, ImageDraw, ImageFont
                test_img = Image.new('RGB', (100, 30), color='white')
                d = ImageDraw.Draw(test_img)
                d.text((10, 10), "TEST", fill='black')
                test_result = pytesseract.image_to_string(test_img).strip()
                if not test_result:
                    components['OCR'] = False
            except:
                components['OCR'] = False
    except:
        components['OCR'] = False
    
    # BLIP Setup
    try:
        from transformers import BlipProcessor, BlipForConditionalGeneration
        import torch
        components['BLIP'] = True
    except:
        pass
    
    # Sentence Transformers Setup
    try:
        from sentence_transformers import SentenceTransformer, util
        components['SentenceTransformers'] = True
    except:
        pass
    
    # Gemini Setup
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        components['Gemini'] = True
    except:
        pass
    
    # YOLO Setup
    try:
        from ultralytics import YOLO
        components['YOLO'] = True
    except:
        pass
    
    return components
