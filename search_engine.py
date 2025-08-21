# Visual Memory Search - AI Search Engine
import os
import glob
import time
from PIL import Image
import google.generativeai as genai
from config import setup_dependencies

class VisualMemorySearchEngine:
    def __init__(self, components):
        self.components = components
        self.index = []
        self.models = {}
        self.load_models()
    
    def load_models(self):
        """Load AI models based on available components"""
        # Load Gemini
        if self.components['Gemini']:
            try:
                self.models['gemini'] = genai.GenerativeModel('gemini-2.0-flash')
            except:
                try:
                    self.models['gemini'] = genai.GenerativeModel('gemini-1.5-flash')
                except:
                    pass
        
        # Load BLIP
        if self.components['BLIP']:
            try:
                from transformers import BlipProcessor, BlipForConditionalGeneration
                self.models['blip_processor'] = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
                self.models['blip_model'] = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
            except Exception as e:
                print(f"Failed to load BLIP: {e}")
        
        # Load Sentence Transformers
        if self.components['SentenceTransformers']:
            try:
                from sentence_transformers import SentenceTransformer
                self.models['sentence_transformer'] = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                print(f"Failed to load Sentence Transformers: {e}")
        
        # Load YOLO
        if self.components['YOLO']:
            try:
                from ultralytics import YOLO
                self.models['yolo'] = YOLO('yolov8n.pt')  # Using nano version for speed
                print("✓ YOLO model loaded successfully")
            except Exception as e:
                print(f"Failed to load YOLO: {e}")
    
    def extract_ocr_text(self, image_path):
        """Extract text using OCR"""
        if not self.components['OCR']:
            return "[OCR not available - Tesseract not found]"
        
        try:
            import pytesseract
            img = Image.open(image_path).convert('RGB')
            
            # Use better OCR configuration
            custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!@#$%^&*()_+-=[]{}|;:",.<>?/~` '
            text = pytesseract.image_to_string(img, config=custom_config)
            
            extracted_text = text.strip()
            if not extracted_text:
                return "[No text detected in image]"
            return extracted_text
        except Exception as e:
            return f"[OCR error: {e}]"
    
    def generate_blip_description(self, image_path):
        """Generate BLIP description"""
        if 'blip_processor' not in self.models or 'blip_model' not in self.models:
            return "[BLIP not available]"
        
        try:
            image = Image.open(image_path).convert('RGB')
            inputs = self.models['blip_processor'](image, return_tensors="pt")
            
            import torch
            with torch.no_grad():
                out = self.models['blip_model'].generate(**inputs, max_length=50, num_beams=5)
            
            description = self.models['blip_processor'].decode(out[0], skip_special_tokens=True)
            return description
        except Exception as e:
            return f"[BLIP error: {e}]"
    
    def detect_objects_yolo(self, image_path):
        """Detect objects using YOLO"""
        if 'yolo' not in self.models:
            return "[YOLO not available]"
        
        try:
            # Run YOLO detection
            results = self.models['yolo'](image_path, verbose=False)
            
            detected_objects = []
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get class name and confidence
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        class_name = self.models['yolo'].names[class_id]
                        
                        # Only include objects with reasonable confidence
                        if confidence > 0.3:
                            detected_objects.append(f"{class_name} ({confidence:.2f})")
            
            if detected_objects:
                return "Objects detected: " + ", ".join(detected_objects)
            else:
                return "No objects detected with high confidence"
        except Exception as e:
            return f"[YOLO error: {e}]"
    
    def generate_gemini_description(self, image_path):
        """Generate Gemini description"""
        if 'gemini' not in self.models:
            return "[Gemini not available]"
        
        try:
            image = Image.open(image_path)
            prompt = """Analyze this screenshot comprehensively and provide a detailed description including:

1. **UI Elements & Interface**: Describe all visible buttons, text fields, menus, toolbars, panels, and navigation elements
2. **Visual Layout & Design**: Note colors, themes, positioning, window layouts, and visual hierarchy
3. **Text Content**: Extract and describe any visible text, labels, error messages, code, or content
4. **Application Context**: Identify the software/application, its purpose, and current state
5. **Interactive Elements**: Note clickable elements, input fields, dropdown menus, checkboxes, etc.
6. **Technical Details**: If it's code/terminal/error, describe the technical context
7. **Visual Indicators**: Status indicators, progress bars, notifications, icons, or symbols

Be comprehensive and specific about what you see. Include technical terms when relevant. Describe the complete scene in detail for someone who cannot see the image."""
            
            response = self.models['gemini'].generate_content([prompt, image])
            
            # Handle response properly
            if hasattr(response, 'text') and response.text:
                result = response.text.strip()
            elif hasattr(response, 'parts') and response.parts:
                result = ''.join(part.text for part in response.parts if hasattr(part, 'text'))
            else:
                result = "[Gemini response empty]"
            
            time.sleep(0.3)  # Rate limiting
            return result if result else "[Gemini returned empty response]"
            
        except Exception as e:
            return f"[Gemini error: {e}]"
    
    def build_index(self, folder_path, progress_callback=None):
        """Build search index for images in folder"""
        try:
            self.index = []
            image_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')
            
            # Fix duplicate image counting
            image_files = set()  # Use set to avoid duplicates
            for ext in image_extensions:
                pattern1 = os.path.join(folder_path, f'*{ext}')
                pattern2 = os.path.join(folder_path, f'*{ext.upper()}')
                image_files.update(glob.glob(pattern1))
                image_files.update(glob.glob(pattern2))
            
            image_files = sorted(list(image_files))  # Convert to sorted list
            
            for i, img_path in enumerate(image_files):
                if progress_callback:
                    progress_callback(i + 1, len(image_files), img_path)
                
                try:
                    # Extract all available information
                    ocr_text = self.extract_ocr_text(img_path)
                    blip_desc = self.generate_blip_description(img_path)
                    yolo_objects = self.detect_objects_yolo(img_path)
                    gemini_desc = self.generate_gemini_description(img_path)
                    
                    # Combine descriptions
                    visual_desc = f"BLIP: {blip_desc} | YOLO: {yolo_objects} | GEMINI: {gemini_desc}"
                    combined_text = f"OCR: {ocr_text} VISUAL: {visual_desc}"
                    
                    # Generate embedding if available
                    embedding = None
                    if 'sentence_transformer' in self.models:
                        try:
                            embedding = self.models['sentence_transformer'].encode(combined_text, convert_to_tensor=True)
                        except Exception as e:
                            print(f"Embedding error for {img_path}: {e}")
                    
                    self.index.append({
                        'path': img_path,
                        'filename': os.path.basename(img_path),
                        'ocr': ocr_text,
                        'visual_desc': visual_desc,
                        'combined_text': combined_text,
                        'embedding': embedding
                    })
                    
                except Exception as e:
                    print(f"Error processing {img_path}: {e}")
                    continue
            
            return True
        except Exception as e:
            print(f"Indexing failed: {e}")
            return False
    
    def search(self, query, top_k=5):
        """Search the index"""
        if not self.index:
            return []
        
        scores = []
        
        if 'sentence_transformer' in self.models and self.index[0].get('embedding') is not None:
            # Semantic search
            try:
                from sentence_transformers import util
                query_embedding = self.models['sentence_transformer'].encode(query, convert_to_tensor=True)
                
                for item in self.index:
                    if item['embedding'] is not None:
                        similarity = util.pytorch_cos_sim(query_embedding, item['embedding']).item()
                        
                        # Boost for exact word matches
                        query_lower = query.lower()
                        text_lower = item['combined_text'].lower()
                        word_matches = sum(1 for word in query_lower.split() if word in text_lower)
                        boost = word_matches * 0.1
                        
                        final_score = similarity + boost
                        scores.append((final_score, item))
            except Exception as e:
                print(f"Semantic search failed: {e}")
                # Fall back to text search
                scores = self._text_search(query)
        else:
            # Text-based search
            scores = self._text_search(query)
        
        # Sort and return top results
        scores.sort(reverse=True, key=lambda x: x[0])
        return scores[:top_k]
    
    def _text_search(self, query):
        """Fallback text-based search"""
        query_lower = query.lower()
        query_words = query_lower.split()
        scores = []
        
        for item in self.index:
            text_lower = item['combined_text'].lower()
            score = 0
            
            # Exact phrase match
            if query_lower in text_lower:
                score += 10
            
            # Word matches
            word_matches = sum(1 for word in query_words if word in text_lower)
            score += word_matches * 2
            
            # OCR text bonus
            if any(word in item['ocr'].lower() for word in query_words):
                score += 3
            
            if score > 0:
                scores.append((score, item))
        
        return scores
    
    def is_indexed(self):
        """Check if images are indexed"""
        return len(self.index) > 0
