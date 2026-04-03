import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
import math
import os
import time
import shutil
import hashlib
import json
from datetime import datetime

# Critical Hackathon Imports
try:
    from send2trash import send2trash
except ImportError:
    print("CRITICAL ERROR: Please run 'pip install send2trash' in your terminal.")
    exit()

try:
    import matplotlib.pyplot as plt
except ImportError:
    print("CRITICAL ERROR: Please run 'pip install matplotlib' in your terminal.")
    exit()

# --- DESIGN SYSTEM ---
BG_COLOR = "#0D0D0D"      
CARD_BG = "#1A1A1A"       
PRIMARY = "#1F538D"       
SUCCESS = "#00FF99"       
DANGER = "#FF3B3B"        
WARNING = "#FFC107"       

# ==========================================
# 🧠 THE LOGISTIC REGRESSION ML ENGINE
# ==========================================
class LogisticRegressionAI:
    def __init__(self):
        self.weights = [0.002, 0.08, 5.0] 
        self.bias = -3.5 

    def sigmoid(self, z):
        return 1 / (1 + math.exp(-z))

    def predict_probability(self, size_mb, days_unused, is_duplicate):
        z = (self.weights[0] * size_mb) + (self.weights[1] * days_unused) + (self.weights[2] * is_duplicate) + self.bias
        return self.sigmoid(z)

# ==========================================
# 💻 THE DATA MODEL
# ==========================================
class VirtualAsset:
    def __init__(self, name, f_type, size, days, is_duplicate, path):
        self.name = name
        self.type = f_type
        self.size = size
        self.days = days
        self.is_duplicate = is_duplicate
        self.path = path
        self.prediction = "WAITING..."
        self.confidence = 0.0

# ==========================================
# 🎨 THE DASHBOARD
# ==========================================
ctk.set_appearance_mode("Dark")

class StorageOptimizerPro(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Neural-Core Storage Optimizer v17.0 [ULTIMATE EDITION]")
        self.geometry("1400x850")
        self.configure(fg_color=BG_COLOR)
        
        try:
            self.state("zoomed") 
        except:
            pass

        self.ai_model = LogisticRegressionAI()
        self.files = [] 
        self.backup_folder = None 
        self.deleted_files = [] 
        self.current_folder = None 
        
        # 🔥 GRAPH TRACKING VARIABLES 🔥
        self.before_storage = 0
        self.after_storage = 0
        
        self.history_file = "backup_history.json"
        if not os.path.exists(self.history_file):
            with open(self.history_file, "w") as f:
                json.dump([], f)

        self.setup_layout()

    def setup_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR ---
        self.sidebar = ctk.CTkFrame(self, width=330, corner_radius=0, fg_color="#121212")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(13, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="NEURAL CORE\nOPTIMIZER", font=ctk.CTkFont(size=22, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 20))

        self.status_label = ctk.CTkLabel(self.sidebar, text="● System Idle", text_color="#888888", font=ctk.CTkFont(size=14))
        self.status_label.grid(row=1, column=0, padx=20, pady=(0, 10))

        btn_font = ctk.CTkFont(family="Segoe UI", size=14, weight="bold")
        
        self.btn_load = ctk.CTkButton(self.sidebar, text="1. Ingest Directory", height=40, corner_radius=15, font=btn_font, fg_color="#E67E22", hover_color="#D35400", command=self.load_real_files)
        self.btn_load.grid(row=2, column=0, padx=20, pady=5)

        self.btn_backup = ctk.CTkButton(self.sidebar, text="2. Set Backup Vault", height=40, corner_radius=15, font=btn_font, fg_color="#27AE60", hover_color="#1E8449", command=self.select_backup_folder)
        self.btn_backup.grid(row=3, column=0, padx=20, pady=5)

        self.btn_scan = ctk.CTkButton(self.sidebar, text="3. Run ML Inference", height=40, corner_radius=15, font=btn_font, fg_color=PRIMARY, state="disabled", command=self.run_ml_scan)
        self.btn_scan.grid(row=4, column=0, padx=20, pady=5)

        self.btn_clean = ctk.CTkButton(self.sidebar, text="4. Execute Optimization", height=40, corner_radius=15, font=btn_font, fg_color=DANGER, hover_color="#800000", state="disabled", command=self.execute_cleanup)
        self.btn_clean.grid(row=5, column=0, padx=20, pady=5)

        # MODE SELECTOR
        self.delete_mode = ctk.StringVar(value="backup") 
        self.radio_backup = ctk.CTkRadioButton(self.sidebar, text="Backup Vault (Safe)", variable=self.delete_mode, value="backup", font=ctk.CTkFont(weight="bold"), fg_color=SUCCESS, hover_color=SUCCESS)
        self.radio_backup.grid(row=6, column=0, padx=25, pady=(10, 5), sticky="w")
        self.radio_delete = ctk.CTkRadioButton(self.sidebar, text="Direct Delete (Permanent)", variable=self.delete_mode, value="delete", font=ctk.CTkFont(weight="bold"), fg_color=DANGER, hover_color=DANGER)
        self.radio_delete.grid(row=7, column=0, padx=25, pady=5, sticky="w")

        # UTILITY BUTTONS
        self.btn_restore = ctk.CTkButton(self.sidebar, text="↺ Restore Optimization", height=40, corner_radius=15, font=btn_font, fg_color="#3498DB", hover_color="#2980B9", state="disabled", command=self.restore_files)
        self.btn_restore.grid(row=8, column=0, padx=20, pady=(15, 5))

        self.btn_refresh = ctk.CTkButton(self.sidebar, text="🔄 Refresh Live Folder", height=40, corner_radius=15, font=btn_font, fg_color="#6C757D", hover_color="#5A6268", command=self.refresh_folder)
        self.btn_refresh.grid(row=9, column=0, padx=20, pady=5)

        self.btn_history = ctk.CTkButton(self.sidebar, text="📜 View Audit Log", height=40, corner_radius=15, font=btn_font, fg_color="#8E44AD", hover_color="#732D91", command=self.show_history)
        self.btn_history.grid(row=10, column=0, padx=20, pady=5)

        # 🔥 NEW: GRAPH BUTTON (DISABLED INITIALLY) 🔥
        self.btn_graph = ctk.CTkButton(self.sidebar, text="📊 View Storage Graph", height=40, corner_radius=15, font=btn_font, fg_color="#6C757D", hover_color="#5A6268", state="disabled", command=self.open_graph)
        self.btn_graph.grid(row=11, column=0, padx=20, pady=5)

        self.storage_label = ctk.CTkLabel(self.sidebar, text="Drive Saturation:", text_color="#888888")
        self.storage_label.grid(row=14, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.storage_bar = ctk.CTkProgressBar(self.sidebar, progress_color=PRIMARY)
        self.storage_bar.grid(row=15, column=0, padx=20, pady=(5, 30), sticky="ew")
        self.storage_bar.set(0.0) 

        # --- MAIN DASHBOARD AREA ---
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        self.main_frame.grid_columnconfigure((0, 1, 2), weight=1)
        self.main_frame.grid_rowconfigure(2, weight=1)

        self.title_label = ctk.CTkLabel(self.main_frame, text="AI STORAGE OPTIMIZATION DASHBOARD", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"), text_color="white")
        self.title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20), sticky="w", padx=10)

        self.card_assets = self.create_metric_card(self.main_frame, "Assets Ingested", "0", 0)
        self.card_health = self.create_metric_card(self.main_frame, "Data Health", "---", 1)
        self.card_saved = self.create_metric_card(self.main_frame, "Projected Waste", "0 MB", 2)

        table_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        table_frame.grid(row=2, column=0, columnspan=3, sticky="nsew", pady=(25, 0))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#121212", foreground="white", rowheight=40, fieldbackground="#121212", borderwidth=0, font=('Segoe UI', 11))
        style.configure("Treeview.Heading", background=CARD_BG, foreground="white", font=('Segoe UI', 12, 'bold'), borderwidth=0)
        style.map('Treeview', background=[('selected', PRIMARY)])

        columns = ("Asset", "Type", "Size (MB)", "Latency (Days)", "AI Prediction", "Confidence")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree.tag_configure("danger", background="#2B0D0D", foreground=DANGER)
        self.tree.tag_configure("safe", background="#0D2B1F", foreground=SUCCESS)
        self.tree.tag_configure("waiting", background="#121212", foreground="#888888")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center")
            
        self.tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

    def create_metric_card(self, parent, title, value, col):
        card = ctk.CTkFrame(parent, height=130, corner_radius=20, fg_color=CARD_BG)
        card.grid(row=1, column=col, sticky="nsew", padx=10)
        card.grid_propagate(False)
        
        lbl_title = ctk.CTkLabel(card, text=title, text_color="#888888", font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"))
        lbl_title.pack(anchor="w", padx=25, pady=(25, 5))
        
        lbl_val = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold"))
        lbl_val.pack(anchor="w", padx=25)
        return lbl_val

    def save_history(self, record):
        try:
            with open(self.history_file, "r") as f:
                data = json.load(f)
        except Exception:
            data = []

        data.append(record)

        with open(self.history_file, "w") as f:
            json.dump(data, f, indent=4)

    def show_history(self):
        window = ctk.CTkToplevel(self)
        window.title("System Audit Log - Backup History")
        window.geometry("1000x500")
        window.configure(fg_color=BG_COLOR)
        window.grab_set()

        title_lbl = ctk.CTkLabel(window, text="Archived Asset Log", font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"))
        title_lbl.pack(pady=(20, 10))

        frame = ctk.CTkFrame(window, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        columns = ("Asset Name", "Original Path", "Vault Location", "Timestamp")
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)

        for col in columns:
            tree.heading(col, text=col)
        
        tree.column("Asset Name", width=150, anchor="w")
        tree.column("Original Path", width=300, anchor="w")
        tree.column("Vault Location", width=300, anchor="w")
        tree.column("Timestamp", width=150, anchor="center")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        try:
            with open(self.history_file, "r") as f:
                data = json.load(f)

            for item in reversed(data):
                tree.insert("", "end", values=(
                    item.get("name", "N/A"),
                    item.get("original_path", "N/A"),
                    item.get("backup_path", "N/A"),
                    item.get("time", "N/A")
                ))
        except Exception as e:
            messagebox.showerror("Log Error", f"Could not read history.\n{e}", parent=window)

    # 🔥 NEW: GRAPH VISUALIZATION ENGINE 🔥
    def open_graph(self):
        if self.before_storage == 0:
            messagebox.showwarning("No Data", "Please run an optimization first.")
            return

        plt.style.use('dark_background')
        fig, ax = plt.subplots(figsize=(7, 5))
        fig.patch.set_facecolor(BG_COLOR)
        ax.set_facecolor(BG_COLOR)

        labels = ["Before Cleanup", "After Cleanup"]
        values = [self.before_storage, self.after_storage]
        colors = [WARNING, SUCCESS]

        # Plot bar chart
        bars = ax.bar(labels, values, color=colors, width=0.5)

        plt.title("Storage Optimization Impact", color='white', fontweight='bold', fontsize=16)
        plt.xlabel("System State", color='#888888', fontsize=12)
        plt.ylabel("Storage Volume (MB)", color='#888888', fontsize=12)

        # Draw values on top of bars
        for bar in bars:
            yval = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2, yval + (max(values)*0.02), f"{round(yval, 1)} MB", ha='center', va='bottom', color='white', fontweight='bold', fontsize=12)

        # Remove top and right borders for a cleaner look
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#333333')
        ax.spines['bottom'].set_color('#333333')

        plt.tight_layout()
        plt.show()

    def select_backup_folder(self):
        folder = filedialog.askdirectory(title="Select Target Backup Vault")
        if folder:
            self.backup_folder = folder
            self.status_label.configure(text="✔ Backup Vault Active", text_color=SUCCESS)
            if len(self.files) > 0:
                self.btn_clean.configure(state="normal")
        else:
            self.backup_folder = None
            self.status_label.configure(text="⚠ Backup Vault Required (For Safe Mode)", text_color=WARNING)

    def get_file_hash(self, path, size_mb):
        hasher = hashlib.md5()
        try:
            with open(path, 'rb') as f:
                if size_mb > 50:
                    hasher.update(f.read(5 * 1024 * 1024))
                else:
                    while chunk := f.read(4096):
                        hasher.update(chunk)
            return hasher.hexdigest()
        except Exception:
            return path

    def load_real_files(self):
        folder_path = filedialog.askdirectory(title="Select Target Storage Directory")
        if not folder_path: return

        self.current_folder = folder_path
        self.files = []
        file_map = {} 
        total_size = 0

        self.status_label.configure(text="● Ingesting & Hashing...", text_color=WARNING)
        self.update()

        try:
            for filename in os.listdir(folder_path):
                full_path = os.path.join(folder_path, filename)
                
                if os.path.isfile(full_path):
                    size_mb = round(os.path.getsize(full_path) / (1024 * 1024), 2)
                    total_size += size_mb
                    
                    last_access = os.path.getatime(full_path)
                    days_unused = int((time.time() - last_access) / (60 * 60 * 24))
                    file_type = filename.split('.')[-1].upper() if '.' in filename else "SYS"

                    file_hash = self.get_file_hash(full_path, size_mb)
                    is_duplicate = 1 if file_hash in file_map else 0
                    file_map[file_hash] = True

                    asset = VirtualAsset(filename, file_type, size_mb, days_unused, is_duplicate, full_path)
                    self.files.append(asset)
        except Exception as e:
            messagebox.showerror("Access Error", f"Could not read directory.\n{str(e)}")
            return

        self.card_assets.configure(text=str(len(self.files)))
        self.card_health.configure(text="SCAN REQ", text_color=WARNING)
        self.card_saved.configure(text=f"{round(total_size, 1)} MB")
        self.storage_bar.set(0.85)
        
        self.btn_scan.configure(state="normal")
        self.btn_clean.configure(state="disabled") 
        self.status_label.configure(text="✔ Directory Linked. Ready for Inference.", text_color=SUCCESS)
        self.populate_table()

    def refresh_folder(self):
        if not self.current_folder: return

        self.status_label.configure(text="● Refreshing Live File State...", text_color=WARNING)
        self.update()

        self.files = []
        file_map = {}
        total_size = 0

        try:
            for filename in os.listdir(self.current_folder):
                full_path = os.path.join(self.current_folder, filename)

                if os.path.isfile(full_path):
                    size_mb = round(os.path.getsize(full_path) / (1024 * 1024), 2)
                    total_size += size_mb

                    last_access = os.path.getatime(full_path)
                    days_unused = int((time.time() - last_access) / (60 * 60 * 24))
                    file_type = filename.split('.')[-1].upper() if '.' in filename else "SYS"

                    file_hash = self.get_file_hash(full_path, size_mb)
                    is_duplicate = 1 if file_hash in file_map else 0
                    file_map[file_hash] = True

                    asset = VirtualAsset(filename, file_type, size_mb, days_unused, is_duplicate, full_path)
                    self.files.append(asset)
                    
        except Exception as e:
            messagebox.showerror("Sync Error", f"Failed to refresh directory.\n{str(e)}")
            return

        self.card_assets.configure(text=str(len(self.files)))
        self.card_health.configure(text="LIVE SYNCED", text_color=SUCCESS)
        self.card_saved.configure(text=f"{round(total_size, 1)} MB", text_color="white")
        self.storage_bar.set(0.85)
        
        self.btn_scan.configure(state="normal")
        self.btn_clean.configure(state="disabled") 
        
        self.populate_table()
        self.status_label.configure(text="✔ Live Sync Complete.", text_color=SUCCESS)

    def populate_table(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        for f in self.files:
            conf_str = f"{f.confidence * 100:.1f}%" if f.confidence > 0 else "---"
            
            if f.prediction == "WAITING...": tag = "waiting"
            elif f.confidence > 0.65: tag = "danger"
            else: tag = "safe"

            self.tree.insert("", "end", values=(f.name, f.type, f.size, f.days, f.prediction, conf_str), tags=(tag,))

    def run_ml_scan(self):
        self.status_label.configure(text="● Running Sigmoid Math...", text_color=WARNING)
        self.update()
        self.after(500)

        junk_count = 0
        projected_waste = 0

        for f in self.files:
            prob = self.ai_model.predict_probability(f.size, f.days, f.is_duplicate)
            f.confidence = prob
            
            if prob > 0.65:
                f.prediction = "PREDICTED: WASTE"
                junk_count += 1
                projected_waste += f.size
            else:
                f.prediction = "SAFE: ACTIVE"

        if len(self.files) == 0: health = 100
        else: health = int(((len(self.files) - junk_count) / len(self.files)) * 100)
        
        color = DANGER if health < 80 else SUCCESS
        
        self.card_health.configure(text=f"{health}%", text_color=color)
        self.card_saved.configure(text=f"{round(projected_waste, 1)} MB", text_color=DANGER)
        self.status_label.configure(text="✔ Inference Complete", text_color=SUCCESS)
        
        self.btn_clean.configure(state="normal") 
        self.populate_table()

    def execute_cleanup(self):
        if self.delete_mode.get() == "delete":
            confirm = messagebox.askyesno("CRITICAL WARNING", "You have selected Direct Delete.\n\nThis will PERMANENTLY destroy flagged files.\n\nProceed?")
            if not confirm: return
                
        elif self.delete_mode.get() == "backup" and not self.backup_folder:
            messagebox.showwarning("Backup Required", "Please select a Backup Vault before running Safe Mode.")
            return

        # 🔥 STORE BEFORE STATE 🔥
        self.before_storage = sum(f.size for f in self.files)

        removed = 0
        saved_space = 0
        new_files = []
        self.deleted_files.clear() 

        self.status_label.configure(text="● Executing Operation...", text_color=WARNING)
        self.update()

        for f in self.files:
            if f.confidence > 0.65:  
                try:
                    if self.delete_mode.get() == "backup":
                        base, ext = os.path.splitext(f.name)
                        destination = os.path.join(self.backup_folder, f.name)
                        
                        counter = 1
                        while os.path.exists(destination):
                            destination = os.path.join(self.backup_folder, f"{base}_copy{counter}{ext}")
                            counter += 1
                        
                        shutil.move(f.path, destination)
                        
                        self.deleted_files.append({
                            "original_path": f.path,
                            "backup_path": destination,
                            "asset_data": f  
                        })

                        record = {
                            "name": f.name,
                            "original_path": f.path,
                            "backup_path": destination,
                            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        self.save_history(record)
                    
                    elif self.delete_mode.get() == "delete":
                        os.remove(f.path)
                        record = {
                            "name": f.name,
                            "original_path": f.path,
                            "backup_path": "Permanently Deleted",
                            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        self.save_history(record)

                    removed += 1
                    saved_space += f.size
                    
                except Exception as e:
                    print(f"❌ ERROR ON '{f.name}': {str(e)}")
                    f.prediction = "ERROR: LOCKED"
                    new_files.append(f) 
            else:
                new_files.append(f) 

        # 🔥 STORE AFTER STATE 🔥
        self.files = new_files
        self.after_storage = sum(f.size for f in self.files)
        
        # 🔥 UNLOCK & HIGHLIGHT GRAPH BUTTON 🔥
        self.btn_graph.configure(state="normal", fg_color=PRIMARY, hover_color="#153b66")
        
        self.card_assets.configure(text=f"{len(self.files)}")
        self.card_health.configure(text="100%", text_color=SUCCESS)
        self.card_saved.configure(text=f"0 MB", text_color="white")
        self.storage_bar.set(0.30) 
        self.btn_clean.configure(state="disabled") 
        self.populate_table()
        
        if self.delete_mode.get() == "backup":
            self.status_label.configure(text="✔ Optimization Archived", text_color=SUCCESS)
            if removed > 0: self.btn_restore.configure(state="normal")
            messagebox.showinfo("Success", f"Recovered {round(saved_space, 1)} MB.\nSafely archived to Vault.")
        else:
            self.status_label.configure(text="✔ Data Permanently Purged", text_color=DANGER)
            self.btn_restore.configure(state="disabled") 
            messagebox.showinfo("Success", f"Recovered {round(saved_space, 1)} MB.\nFiles have been permanently deleted.")

    def restore_files(self):
        if not self.deleted_files: return

        restored = 0
        restored_space = 0
        self.status_label.configure(text="● Restoring from Vault...", text_color=WARNING)
        self.update()

        for item in self.deleted_files:
            try:
                backup_path = item["backup_path"]
                original_path = item["original_path"]
                asset = item["asset_data"]

                if os.path.exists(backup_path):
                    base, ext = os.path.splitext(original_path)
                    counter = 1
                    while os.path.exists(original_path):
                        original_path = f"{base}_restored{counter}{ext}"
                        counter += 1

                    shutil.move(backup_path, original_path)
                    asset.path = original_path
                    asset.prediction = "WAITING..."
                    self.files.append(asset) 
                    restored += 1
                    restored_space += asset.size
            except Exception as e:
                print("Restore error:", e)

        self.deleted_files.clear()
        self.btn_restore.configure(state="disabled") 

        self.card_assets.configure(text=f"{len(self.files)}")
        self.card_health.configure(text="SCAN REQ", text_color=WARNING)
        self.storage_bar.set(0.85) 
        
        self.btn_scan.configure(state="normal") 
        self.populate_table()
        self.status_label.configure(text="✔ Files Restored", text_color=SUCCESS)
        
        messagebox.showinfo("Restore Complete", f"Restored {restored} files.\nReclaimed {round(restored_space, 1)} MB to original directory.")

if __name__ == "__main__":
    app = StorageOptimizerPro()
    app.mainloop()