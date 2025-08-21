# Visual Memory Search - GUI Interface
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from tkinter.ttk import Progressbar
import threading
import os
import glob
from PIL import Image, ImageTk
from config import setup_dependencies
from search_engine import VisualMemorySearchEngine
from results_display import ResultsDisplayHandler

class VisualSearchGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔍 Visual Memory Search Pro")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Set application icon and styling
        self.setup_styling()
        
        # Initialize components
        self.components = setup_dependencies()
        self.search_engine = None
        self.current_folder = None
        self.search_results = []
        
        self.create_widgets()
        self.setup_search_engine()
        
        # Initialize results display handler
        self.results_handler = ResultsDisplayHandler(self)
        
    def setup_styling(self):
        """Configure modern styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), background='#f0f0f0')
        style.configure('Subtitle.TLabel', font=('Segoe UI', 10), background='#f0f0f0')
        style.configure('Success.TLabel', font=('Segoe UI', 9), foreground='green', background='#f0f0f0')
        style.configure('Error.TLabel', font=('Segoe UI', 9), foreground='red', background='#f0f0f0')
        style.configure('Big.TButton', font=('Segoe UI', 11, 'bold'))
        
    def create_widgets(self):
        """Create the main GUI layout"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title section
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        
        ttk.Label(title_frame, text="🔍 Visual Memory Search Pro", style='Title.TLabel').pack()
        ttk.Label(title_frame, text="Search your screenshots using natural language and AI vision", 
                 style='Subtitle.TLabel').pack()
        
        # Status indicators
        status_frame = ttk.LabelFrame(main_frame, text="🔧 System Status", padding="10")
        status_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.status_labels = {}
        col = 0
        for component, status in self.components.items():
            color = 'Success.TLabel' if status else 'Error.TLabel'
            icon = '✅' if status else '❌'
            self.status_labels[component] = ttk.Label(status_frame, 
                                                     text=f"{icon} {component}", 
                                                     style=color)
            self.status_labels[component].grid(row=0, column=col, padx=10)
            col += 1
        
        # Folder selection section
        folder_frame = ttk.LabelFrame(main_frame, text="📁 Screenshot Folder", padding="10")
        folder_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        folder_frame.columnconfigure(1, weight=1)
        
        ttk.Button(folder_frame, text="Browse Folder", command=self.browse_folder,
                  style='Big.TButton').grid(row=0, column=0, padx=(0, 10))
        
        self.folder_var = tk.StringVar(value="No folder selected")
        self.folder_label = ttk.Label(folder_frame, textvariable=self.folder_var, 
                                     style='Subtitle.TLabel')
        self.folder_label.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        self.index_button = ttk.Button(folder_frame, text="🔄 Index Images", 
                                      command=self.index_images, state='disabled')
        self.index_button.grid(row=0, column=2, padx=(10, 0))
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready")
        self.progress_label = ttk.Label(folder_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=1, column=0, columnspan=3, pady=(5, 0))
        
        self.progress_bar = Progressbar(folder_frame, mode='indeterminate')
        self.progress_bar.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Search section
        search_frame = ttk.LabelFrame(main_frame, text="🔍 Search Query", padding="10")
        search_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        search_frame.columnconfigure(0, weight=1)
        search_frame.rowconfigure(1, weight=1)
        
        # Query input
        query_input_frame = ttk.Frame(search_frame)
        query_input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        query_input_frame.columnconfigure(0, weight=1)
        
        self.query_var = tk.StringVar()
        self.query_entry = ttk.Entry(query_input_frame, textvariable=self.query_var, 
                                    font=('Segoe UI', 11))
        self.query_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        self.query_entry.bind('<Return>', lambda e: self.search_images())
        
        self.search_button = ttk.Button(query_input_frame, text="🔍 Search", 
                                       command=self.search_images, state='disabled',
                                       style='Big.TButton')
        self.search_button.grid(row=0, column=1)
        
        # Example queries
        examples_frame = ttk.Frame(search_frame)
        examples_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=(0, 10), padx=(10, 0))
        
        ttk.Label(examples_frame, text="💡 Example queries:", font=('Segoe UI', 9, 'bold')).pack(anchor='w')
        examples = ["error message", "blue button", "login screen", "settings page", "focus session"]
        for example in examples:
            btn = ttk.Button(examples_frame, text=example, 
                           command=lambda e=example: self.set_query(e))
            btn.pack(anchor='w', pady=1)
        
        # Results section
        self.results_text = scrolledtext.ScrolledText(search_frame, height=20, 
                                                     font=('Consolas', 9))
        self.results_text.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def setup_search_engine(self):
        """Initialize the search engine"""
        try:
            self.search_engine = VisualMemorySearchEngine(self.components)
            self.update_status("Search engine initialized", 'info')
        except Exception as e:
            self.update_status(f"Failed to initialize search engine: {e}", 'error')
    
    def browse_folder(self):
        """Browse for screenshot folder"""
        folder = filedialog.askdirectory(title="Select Screenshot Folder")
        if folder:
            self.current_folder = folder
            self.folder_var.set(folder)
            self.index_button.config(state='normal')
            self.update_status(f"Selected folder: {folder}", 'info')
    
    def index_images(self):
        """Index images in selected folder"""
        if not self.current_folder:
            messagebox.showerror("Error", "Please select a folder first")
            return
        
        # Start indexing in a separate thread
        threading.Thread(target=self._index_images_thread, daemon=True).start()
    
    def _index_images_thread(self):
        """Thread function for indexing images"""
        try:
            self.progress_bar.config(mode='indeterminate')
            self.progress_bar.start()
            self.update_status("Indexing images...", 'info')
            self.index_button.config(state='disabled')
            
            # Count images first - fix duplicate counting
            image_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')
            image_files = set()  # Use set to avoid duplicates
            
            for ext in image_extensions:
                # Convert to lowercase for consistent matching
                pattern1 = os.path.join(self.current_folder, f'*{ext}')
                pattern2 = os.path.join(self.current_folder, f'*{ext.upper()}')
                image_files.update(glob.glob(pattern1))
                image_files.update(glob.glob(pattern2))
            
            image_files = list(image_files)  # Convert back to list
            
            if not image_files:
                self.update_status("No images found in folder", 'error')
                return
            
            # Index images
            success = self.search_engine.build_index(self.current_folder, 
                                                   progress_callback=self.update_indexing_progress)
            
            if success:
                self.update_status(f"Successfully indexed {len(image_files)} images", 'success')
                self.search_button.config(state='normal')
                self.query_entry.focus()
            else:
                self.update_status("Failed to index images", 'error')
                
        except Exception as e:
            self.update_status(f"Indexing error: {e}", 'error')
        finally:
            self.progress_bar.stop()
            self.progress_bar.config(mode='determinate')
            self.index_button.config(state='normal')
    
    def update_indexing_progress(self, current, total, filename):
        """Update progress during indexing"""
        progress = (current / total) * 100
        self.progress_bar.config(mode='determinate', value=progress)
        self.progress_var.set(f"Processing {current}/{total}: {os.path.basename(filename)}")
    
    def set_query(self, query):
        """Set query from example button"""
        self.query_var.set(query)
        self.query_entry.focus()
    
    def search_images(self):
        """Search images with current query"""
        query = self.query_var.get().strip()
        if not query:
            messagebox.showwarning("Warning", "Please enter a search query")
            return
        
        if not self.search_engine or not self.search_engine.is_indexed():
            messagebox.showerror("Error", "Please index images first")
            return
        
        # Start search in separate thread
        threading.Thread(target=self._search_thread, args=(query,), daemon=True).start()
    
    def _search_thread(self, query):
        """Thread function for searching"""
        try:
            self.progress_bar.config(mode='indeterminate')
            self.progress_bar.start()
            self.update_status(f"Searching for: '{query}'", 'info')
            self.search_button.config(state='disabled')
            
            results = self.search_engine.search(query, top_k=5)
            self.results_handler.display_results(results, query)
            
        except Exception as e:
            self.update_status(f"Search error: {e}", 'error')
        finally:
            self.progress_bar.stop()
            self.search_button.config(state='normal')
    
    def update_status(self, message, status_type='info'):
        """Update status message"""
        def _update():
            colors = {
                'info': '#0066cc',
                'success': '#00aa00', 
                'error': '#cc0000',
                'warning': '#ff8800'
            }
            self.progress_var.set(message)
        
        self.root.after(0, _update)
    
    def run(self):
        """Start the GUI application"""
        self.root.mainloop()
