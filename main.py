# Visual Memory Search - Main Application
"""
Visual Memory Search Pro - AI-powered screenshot search engine
Author: Your Name
Version: 1.0
"""

import tkinter as tk
from tkinter import messagebox
from gui import VisualSearchGUI

def main():
    """Main application entry point"""
    try:
        app = VisualSearchGUI()
        app.run()
    except Exception as e:
        print(f"Application error: {e}")
        messagebox.showerror("Fatal Error", f"Application failed to start: {e}")

if __name__ == "__main__":
    main()
