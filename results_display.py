# Visual Memory Search - Results Display Handler
import tkinter as tk
import os

class ResultsDisplayHandler:
    def __init__(self, gui_instance):
        self.gui = gui_instance
    
    def display_results(self, results, query):
        """Display search results in the text widget"""
        self.gui.results_text.delete(1.0, tk.END)
        
        if not results:
            self.gui.results_text.insert(tk.END, f"No results found for '{query}'\n")
            self.gui.update_status("No results found", 'warning')
            return
        
        header = f"🔍 Search Results for: '{query}'\n"
        header += "=" * 80 + "\n\n"
        self.gui.results_text.insert(tk.END, header)
        
        for i, (score, item) in enumerate(results, 1):
            result_text = f"{i}. {item['filename']}\n"
            result_text += f"   📁 Path: {item['path']}\n"
            result_text += f"   🎯 Confidence: {score:.2f}\n"
            
            # Clean OCR text
            ocr_text = item['ocr'].strip()
            if len(ocr_text) > 150:
                ocr_text = ocr_text[:150] + "..."
            if not ocr_text:
                ocr_text = "[No text detected]"
            result_text += f"   📝 OCR Text: {ocr_text}\n"
            
            # Clean AI description - extract meaningful parts
            ai_desc = item['visual_desc']
            clean_ai_desc = self._format_ai_description(ai_desc)
            
            result_text += f"   🤖 {clean_ai_desc}\n"
            result_text += "-" * 80 + "\n\n"
            
            self.gui.results_text.insert(tk.END, result_text)
        
        self.gui.update_status(f"Found {len(results)} results", 'success')
    
    def _format_ai_description(self, ai_desc):
        """Format and clean AI description for display"""
        # Extract BLIP description
        blip_part = ""
        if "BLIP:" in ai_desc:
            blip_start = ai_desc.find("BLIP:") + 5
            blip_end = ai_desc.find(" | YOLO:")
            if blip_end == -1:
                blip_end = ai_desc.find(" | GEMINI:")
            if blip_end == -1:
                blip_end = len(ai_desc)
            blip_part = ai_desc[blip_start:blip_end].strip()
        
        # Extract YOLO objects
        yolo_part = ""
        if "YOLO:" in ai_desc:
            yolo_start = ai_desc.find("YOLO:") + 5
            yolo_end = ai_desc.find(" | GEMINI:")
            if yolo_end == -1:
                yolo_end = len(ai_desc)
            yolo_part = ai_desc[yolo_start:yolo_end].strip()
        
        # Extract Gemini description (first meaningful sentences)
        gemini_part = ""
        if "GEMINI:" in ai_desc:
            gemini_start = ai_desc.find("GEMINI:") + 7
            gemini_text = ai_desc[gemini_start:].strip()
            
            # Get more comprehensive description, up to 500 chars
            if len(gemini_text) > 500:
                # Find last complete sentence within 500 chars
                truncated = gemini_text[:500]
                last_period = truncated.rfind('.')
                if last_period > 100:  # Ensure we have meaningful content
                    gemini_part = truncated[:last_period + 1]
                else:
                    # If no good sentence break, try other punctuation
                    last_punct = max(truncated.rfind('!'), truncated.rfind('?'), truncated.rfind(':'))
                    if last_punct > 100:
                        gemini_part = truncated[:last_punct + 1]
                    else:
                        gemini_part = truncated + "..."
            else:
                gemini_part = gemini_text
        
        # Format clean AI description
        clean_ai_desc = ""
        if blip_part:
            clean_ai_desc += f"Visual: {blip_part}"
        if yolo_part:
            if clean_ai_desc:
                clean_ai_desc += f"\n   Objects: {yolo_part}"
            else:
                clean_ai_desc = f"Objects: {yolo_part}"
        if gemini_part:
            if clean_ai_desc:
                clean_ai_desc += f"\n   Analysis: {gemini_part}"
            else:
                clean_ai_desc = f"Analysis: {gemini_part}"
        
        if not clean_ai_desc:
            clean_ai_desc = "[AI analysis unavailable]"
        
        return clean_ai_desc
