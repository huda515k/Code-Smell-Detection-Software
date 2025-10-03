"""
GUI Code Smell Detector
Modern, user-friendly tkinter-based interface for the code smell detection application.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import threading
import os
from smell_detector import CodeSmellDetector


class CodeSmellGUI:
    """Modern GUI application for code smell detection."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Code Smell Detector - Professional Edition")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Configure style
        self.setup_styles()
        
        self.detector = CodeSmellDetector()
        self.selected_files = []
        self.current_report = ""
        
        self.create_widgets()
    
    def setup_styles(self):
        """Configure modern styling for the GUI."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), background='#f0f0f0')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), background='#f0f0f0')
        style.configure('Info.TLabel', font=('Arial', 10), background='#f0f0f0')
        style.configure('Success.TLabel', font=('Arial', 10), foreground='green', background='#f0f0f0')
        style.configure('Error.TLabel', font=('Arial', 10), foreground='red', background='#f0f0f0')
        
        # Button styles
        style.configure('Primary.TButton', font=('Arial', 11, 'bold'))
        style.configure('Secondary.TButton', font=('Arial', 10))
    
    def create_widgets(self):
        """Create the modern GUI widgets."""
        # Main container
        main_container = ttk.Frame(self.root, padding="20")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_container, text="🔍 Code Smell Detector", style='Title.TLabel')
        title_label.pack(pady=(0, 20))
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Analysis Tab
        self.analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analysis_frame, text="📁 File Analysis")
        
        # Results Tab
        self.results_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.results_frame, text="📊 Results")
        
        self.create_analysis_tab()
        self.create_results_tab()
    
    def create_analysis_tab(self):
        """Create the file analysis tab."""
        # File Upload Section
        upload_frame = ttk.LabelFrame(self.analysis_frame, text="📁 Select Python Files", padding="15")
        upload_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # File selection area
        file_area = ttk.Frame(upload_frame)
        file_area.pack(fill=tk.X)
        
        # File list with scrollbar
        list_frame = ttk.Frame(file_area)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.file_listbox = tk.Listbox(list_frame, height=6, font=('Consolas', 10))
        scrollbar_files = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.file_listbox.yview)
        self.file_listbox.configure(yscrollcommand=scrollbar_files.set)
        
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_files.pack(side=tk.RIGHT, fill=tk.Y)
        
        # File buttons
        button_frame = ttk.Frame(file_area)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="📁 Add Files", command=self.add_files, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="🗑️ Remove Selected", command=self.remove_files, 
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="🧹 Clear All", command=self.clear_files, 
                  style='Secondary.TButton').pack(side=tk.LEFT)
        
        # File count label
        self.file_count_label = ttk.Label(button_frame, text="No files selected", style='Info.TLabel')
        self.file_count_label.pack(side=tk.RIGHT)
        
        # Smell Detection Options
        options_frame = ttk.LabelFrame(self.analysis_frame, text="🔍 Detection Options", padding="15")
        options_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Smell checkboxes in a grid
        self.smell_vars = {}
        smells = [
            ('LongMethod', 'Long Method', 'Methods with too many lines'),
            ('GodClass', 'God Class', 'Classes with too many methods/lines'),
            ('DuplicatedCode', 'Duplicated Code', 'Similar code blocks'),
            ('LargeParameterList', 'Large Parameter List', 'Methods with too many parameters'),
            ('MagicNumbers', 'Magic Numbers', 'Hardcoded numeric literals'),
            ('FeatureEnvy', 'Feature Envy', 'Methods using other classes excessively')
        ]
        
        checkbox_frame = ttk.Frame(options_frame)
        checkbox_frame.pack(fill=tk.X)
        
        for i, (key, name, desc) in enumerate(smells):
            var = tk.BooleanVar(value=True)
            self.smell_vars[key] = var
            
            row = i // 2
            col = (i % 2) * 2
            
            cb = ttk.Checkbutton(checkbox_frame, text=name, variable=var, 
                                command=self.update_smell_count)
            cb.grid(row=row, column=col, sticky=tk.W, padx=(0, 20), pady=2)
            
            # Description label
            desc_label = ttk.Label(checkbox_frame, text=desc, style='Info.TLabel')
            desc_label.grid(row=row, column=col+1, sticky=tk.W, padx=(5, 0))
        
        # Smell count
        self.smell_count_label = ttk.Label(options_frame, text="6 smells selected", style='Info.TLabel')
        self.smell_count_label.pack(pady=(10, 0))
        
        # Analysis Button
        analyze_frame = ttk.Frame(self.analysis_frame)
        analyze_frame.pack(fill=tk.X, padx=10, pady=20)
        
        self.analyze_button = ttk.Button(analyze_frame, text="🚀 Analyze Code", 
                                        command=self.analyze_code, style='Primary.TButton')
        self.analyze_button.pack(side=tk.LEFT)
        
        # Progress bar
        self.progress = ttk.Progressbar(analyze_frame, mode='indeterminate', length=300)
        self.progress.pack(side=tk.LEFT, padx=(20, 0))
        
        # Status label
        self.status_label = ttk.Label(analyze_frame, text="Ready to analyze", style='Info.TLabel')
        self.status_label.pack(side=tk.RIGHT)
    
    def create_results_tab(self):
        """Create the results display tab."""
        # Results header
        header_frame = ttk.Frame(self.results_frame)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(header_frame, text="📊 Analysis Results", style='Header.TLabel').pack(side=tk.LEFT)
        
        # Results buttons
        button_frame = ttk.Frame(header_frame)
        button_frame.pack(side=tk.RIGHT)
        
        self.save_button = ttk.Button(button_frame, text="💾 Save Report", 
                                     command=self.save_report, state='disabled', style='Secondary.TButton')
        self.save_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_button = ttk.Button(button_frame, text="🧹 Clear Results", 
                                       command=self.clear_results, style='Secondary.TButton')
        self.clear_button.pack(side=tk.LEFT)
        
        # Results display
        results_container = ttk.Frame(self.results_frame)
        results_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Results text area with better styling
        self.results_text = scrolledtext.ScrolledText(
            results_container, 
            height=25, 
            width=100,
            font=('Consolas', 10),
            wrap=tk.WORD,
            bg='#ffffff',
            fg='#333333',
            insertbackground='#000000',
            selectbackground='#0078d4',
            selectforeground='#ffffff'
        )
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Initial message
        self.results_text.insert(tk.END, "🔍 Code Smell Detector - Professional Edition\n")
        self.results_text.insert(tk.END, "=" * 50 + "\n\n")
        self.results_text.insert(tk.END, "Welcome! Please select Python files and click 'Analyze Code' to begin.\n\n")
        self.results_text.insert(tk.END, "Features:\n")
        self.results_text.insert(tk.END, "• Detect 6 types of code smells\n")
        self.results_text.insert(tk.END, "• Configurable detection thresholds\n")
        self.results_text.insert(tk.END, "• Detailed reports with file locations\n")
        self.results_text.insert(tk.END, "• Export results to files\n\n")
        self.results_text.insert(tk.END, "Ready to analyze your code! 🚀")
        
        # Make text read-only initially
        self.results_text.config(state=tk.DISABLED)
    
    def add_files(self):
        """Add Python files for analysis."""
        files = filedialog.askopenfilenames(
            title="Select Python files to analyze",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")]
        )
        
        for file in files:
            if file not in self.selected_files:
                self.selected_files.append(file)
                self.file_listbox.insert(tk.END, f"📄 {Path(file).name}")
        
        self.update_file_count()
    
    def remove_files(self):
        """Remove selected files from the list."""
        selection = self.file_listbox.curselection()
        if selection:
            index = selection[0]
            self.file_listbox.delete(index)
            del self.selected_files[index]
            self.update_file_count()
        else:
            messagebox.showwarning("No Selection", "Please select a file to remove.")
    
    def clear_files(self):
        """Clear all selected files."""
        if self.selected_files:
            self.selected_files.clear()
            self.file_listbox.delete(0, tk.END)
            self.update_file_count()
    
    def update_file_count(self):
        """Update the file count label."""
        count = len(self.selected_files)
        if count == 0:
            self.file_count_label.config(text="No files selected")
        elif count == 1:
            self.file_count_label.config(text="1 file selected")
        else:
            self.file_count_label.config(text=f"{count} files selected")
    
    def update_smell_count(self):
        """Update the smell count label."""
        active_count = sum(1 for var in self.smell_vars.values() if var.get())
        self.smell_count_label.config(text=f"{active_count} smells selected")
    
    def analyze_code(self):
        """Analyze the selected files for code smells."""
        if not self.selected_files:
            messagebox.showwarning("No Files", "Please select at least one Python file to analyze.")
            return
        
        # Get selected smells
        active_smells = [smell for smell, var in self.smell_vars.items() if var.get()]
        
        if not active_smells:
            messagebox.showwarning("No Smells", "Please select at least one code smell to detect.")
            return
        
        # Switch to results tab
        self.notebook.select(1)
        
        # Disable UI during analysis
        self.analyze_button.config(state='disabled')
        self.progress.start()
        self.status_label.config(text="Analyzing...", style='Info.TLabel')
        
        # Clear previous results
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "🔍 Analyzing code... Please wait...\n")
        self.results_text.insert(tk.END, "=" * 50 + "\n\n")
        self.results_text.config(state=tk.DISABLED)
        
        # Run analysis in a separate thread
        thread = threading.Thread(target=self.run_analysis, args=(active_smells,))
        thread.daemon = True
        thread.start()
    
    def run_analysis(self, active_smells):
        """Run the analysis in a separate thread."""
        try:
            # Configure detector
            self.detector.configure_smells(only_smells=active_smells)
            
            # Analyze files
            all_results = []
            total_files = len(self.selected_files)
            
            for i, file_path in enumerate(self.selected_files):
                # Update progress
                progress_text = f"Analyzing {Path(file_path).name} ({i+1}/{total_files})..."
                self.root.after(0, self.update_progress, progress_text)
                
                results = self.detector.analyze_file(file_path)
                all_results.extend(results)
            
            # Generate report
            report = self.detector.generate_report(all_results)
            
            # Update UI in main thread
            self.root.after(0, self.analysis_complete, report)
            
        except Exception as e:
            self.root.after(0, self.analysis_error, str(e))
    
    def update_progress(self, text):
        """Update progress text."""
        self.status_label.config(text=text)
    
    def analysis_complete(self, report):
        """Handle completion of analysis."""
        self.progress.stop()
        self.analyze_button.config(state='normal')
        self.status_label.config(text="Analysis complete!", style='Success.TLabel')
        
        # Display results
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, report)
        self.results_text.config(state=tk.DISABLED)
        
        self.current_report = report
        self.save_button.config(state='normal')
        
        # Show completion message
        messagebox.showinfo("✅ Analysis Complete", 
                           f"Code smell analysis completed successfully!\n\n"
                           f"Found {len([line for line in report.split('\n') if line.strip() and not line.startswith('=') and not line.startswith('-') and not line.startswith('File:') and not line.startswith('Lines:') and not line.startswith('Severity:') and not line.startswith('Description:')])} code smells.")
    
    def analysis_error(self, error_message):
        """Handle analysis error."""
        self.progress.stop()
        self.analyze_button.config(state='normal')
        self.status_label.config(text="Analysis failed", style='Error.TLabel')
        
        # Display error in results
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, f"❌ Analysis Error\n")
        self.results_text.insert(tk.END, "=" * 50 + "\n\n")
        self.results_text.insert(tk.END, f"An error occurred during analysis:\n\n{error_message}\n\n")
        self.results_text.insert(tk.END, "Please check your files and try again.")
        self.results_text.config(state=tk.DISABLED)
        
        messagebox.showerror("❌ Analysis Error", f"An error occurred during analysis:\n{error_message}")
    
    def save_report(self):
        """Save the analysis report to a file."""
        if not self.current_report:
            messagebox.showwarning("No Report", "No analysis results to save.")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Analysis Report",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.current_report)
                messagebox.showinfo("✅ Report Saved", f"Analysis report saved to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("❌ Save Error", f"Error saving report:\n{str(e)}")
    
    def clear_results(self):
        """Clear the results display."""
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "🔍 Code Smell Detector - Professional Edition\n")
        self.results_text.insert(tk.END, "=" * 50 + "\n\n")
        self.results_text.insert(tk.END, "Results cleared. Ready for new analysis.\n\n")
        self.results_text.insert(tk.END, "Please select Python files and click 'Analyze Code' to begin.")
        self.results_text.config(state=tk.DISABLED)
        
        self.current_report = ""
        self.save_button.config(state='disabled')
        self.status_label.config(text="Ready to analyze", style='Info.TLabel')


def main():
    """Main function to run the GUI application."""
    root = tk.Tk()
    app = CodeSmellGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()