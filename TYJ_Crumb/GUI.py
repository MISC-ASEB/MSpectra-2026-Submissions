# gui.py
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import threading
import asyncio
import sys
import os
from datetime import datetime
import boto3

# Ensure the 'app' module can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.backup_engine import run_backup
from app.config import Config
from app.database import supabase

# Set appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class BackupApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AI Backup System")
        self.geometry("1000x700")
        self.minsize(900, 600)

        # Configure grid layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1)  # Log and file list expand

        # ========== Header ==========
        self.title_label = ctk.CTkLabel(
            self, text="🤖 AI-Powered Backup System",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        self.title_label.grid(row=0, column=0, padx=20, pady=(20, 5))

        self.subtitle_label = ctk.CTkLabel(
            self, text="Incremental · Deduplicated · AI Prioritized",
            font=ctk.CTkFont(size=14)
        )
        self.subtitle_label.grid(row=1, column=0, padx=20, pady=(0, 15))

        # ========== Folder Selection ==========
        self.folder_frame = ctk.CTkFrame(self)
        self.folder_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.folder_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.folder_frame, text="📁 Backup Folder:", font=ctk.CTkFont(size=14, weight="bold"))\
            .grid(row=0, column=0, padx=(10, 5), pady=10, sticky="w")

        self.folder_var = ctk.StringVar(value=Config.BACKUP_ROOT)
        self.folder_entry = ctk.CTkEntry(self.folder_frame, textvariable=self.folder_var,
                                         placeholder_text="Select a folder to back up")
        self.folder_entry.grid(row=0, column=1, padx=5, pady=10, sticky="ew")

        self.browse_btn = ctk.CTkButton(self.folder_frame, text="Browse", command=self.browse_folder, width=80)
        self.browse_btn.grid(row=0, column=2, padx=(5, 10), pady=10)

        # ========== Stats Frame (Aesthetic) ==========
        self.stats_frame = ctk.CTkFrame(self, fg_color=("gray90", "gray20"))
        self.stats_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        self.stats_frame.grid_columnconfigure((0,1,2,3), weight=1)

        # Stats cards
        self.stat_total = self._create_stat_card(self.stats_frame, "📊 Total Backups", "0", 0)
        self.stat_critical = self._create_stat_card(self.stats_frame, "🔴 Critical Files", "0", 1)
        self.stat_normal = self._create_stat_card(self.stats_frame, "🟡 Normal Files", "0", 2)
        self.stat_low = self._create_stat_card(self.stats_frame, "🟢 Low Priority", "0", 3)
        self.stat_saved = self._create_stat_card(self.stats_frame, "💾 Storage Saved", "0 MB", 0, row=1)
        self.stat_last = self._create_stat_card(self.stats_frame, "⏱️ Last Backup", "Never", 1, row=1)

        # ========== Start Button ==========
        self.start_btn = ctk.CTkButton(self, text="🚀 Start Backup", command=self.start_backup,
                                       font=ctk.CTkFont(size=16, weight="bold"), height=45, corner_radius=10)
        self.start_btn.grid(row=4, column=0, padx=20, pady=(10, 10))

        # Progress bar
        self.progress = ctk.CTkProgressBar(self, mode="indeterminate")
        self.progress.grid(row=5, column=0, padx=20, pady=(0, 10), sticky="ew")
        self.progress.set(0)

        # ========== Tab View: Logs & Files ==========
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=6, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.tabview.add("📜 Live Log")
        self.tabview.add("📁 Backed-up Files")

        # Log tab
        self.log_text = ctk.CTkTextbox(self.tabview.tab("📜 Live Log"), wrap="word", font=ctk.CTkFont(size=12))
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)

        # Files tab (list of files with download buttons)
        self.files_frame = ctk.CTkScrollableFrame(self.tabview.tab("📁 Backed-up Files"))
        self.files_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.refresh_files_list()

        # Status bar
        self.status_label = ctk.CTkLabel(self, text="Ready", anchor="w", font=ctk.CTkFont(size=12, slant="italic"))
        self.status_label.grid(row=7, column=0, padx=20, pady=(0, 10), sticky="ew")

        # Load stats on startup
        self.after(500, self.refresh_stats)

    def _create_stat_card(self, parent, label, value, col, row=0):
        """Create a stylish stat card inside the stats frame."""
        card = ctk.CTkFrame(parent, fg_color=("gray85", "gray25"), corner_radius=10)
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=12, weight="bold"))\
            .pack(pady=(12, 0))
        value_label = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=24, weight="bold"))
        value_label.pack(pady=(5, 12))
        return value_label

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_var.set(folder)
            self.log(f"📂 Selected folder: {folder}")

    def log(self, message):
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.update_idletasks()

    def set_status(self, text):
        self.status_label.configure(text=text)
        self.update_idletasks()

    def refresh_stats(self):
        """Fetch stats from Supabase and update stat cards."""
        try:
            # Count files by priority
            critical = supabase.table("files").select("count", count="exact").eq("priority", "critical").execute()
            normal = supabase.table("files").select("count", count="exact").eq("priority", "normal").execute()
            low = supabase.table("files").select("count", count="exact").eq("priority", "low").execute()
            total = supabase.table("files").select("count", count="exact").execute()

            # Last backup time
            last_backup = supabase.table("files").select("backed_up_at").order("backed_up_at", desc=True).limit(1).execute()
            last_time = "Never"
            if last_backup.data:
                dt = datetime.fromisoformat(last_backup.data[0]["backed_up_at"].replace('Z', '+00:00'))
                last_time = dt.strftime("%Y-%m-%d %H:%M")

            # Storage saved (mock for demo – calculate total size of duplicates if you stored size)
            # For now, display placeholder
            saved_mb = "~0 MB"  # could be computed if you track file sizes

            self.stat_total.configure(text=str(total.count))
            self.stat_critical.configure(text=str(critical.count))
            self.stat_normal.configure(text=str(normal.count))
            self.stat_low.configure(text=str(low.count))
            self.stat_saved.configure(text=saved_mb)
            self.stat_last.configure(text=last_time)
        except Exception as e:
            self.log(f"⚠️ Failed to refresh stats: {e}")

    def refresh_files_list(self):
        """Populate the files tab with all backed-up files and download buttons."""
        # Clear existing widgets
        for widget in self.files_frame.winfo_children():
            widget.destroy()

        try:
            result = supabase.table("files").select("path", "priority", "backed_up_at").order("backed_up_at", desc=True).execute()
            files = result.data
            if not files:
                ctk.CTkLabel(self.files_frame, text="No files backed up yet.", font=ctk.CTkFont(size=14)).pack(pady=20)
                return

            # Header
            header_frame = ctk.CTkFrame(self.files_frame, fg_color="transparent")
            header_frame.pack(fill="x", padx=5, pady=(5, 0))
            ctk.CTkLabel(header_frame, text="File Path", font=ctk.CTkFont(size=13, weight="bold"), width=400).grid(row=0, column=0, padx=5, sticky="w")
            ctk.CTkLabel(header_frame, text="Priority", font=ctk.CTkFont(size=13, weight="bold"), width=80).grid(row=0, column=1, padx=5)
            ctk.CTkLabel(header_frame, text="Backup Time", font=ctk.CTkFont(size=13, weight="bold"), width=150).grid(row=0, column=2, padx=5)
            ctk.CTkLabel(header_frame, text="", width=80).grid(row=0, column=3, padx=5)  # download button placeholder

            # List each file
            for i, file in enumerate(files, start=1):
                row_frame = ctk.CTkFrame(self.files_frame, fg_color=("gray95", "gray18") if i % 2 == 0 else "transparent")
                row_frame.pack(fill="x", padx=5, pady=2)

                path = file["path"]
                priority = file["priority"]
                backed_at = file["backed_up_at"][:19] if file["backed_up_at"] else "Unknown"

                # Priority color tag
                priority_color = {"critical": "#ff5555", "normal": "#ffff55", "low": "#55ff55"}.get(priority, "white")

                ctk.CTkLabel(row_frame, text=path, font=ctk.CTkFont(size=12), anchor="w", width=400)\
                    .grid(row=0, column=0, padx=5, pady=3, sticky="w")
                ctk.CTkLabel(row_frame, text=priority, font=ctk.CTkFont(size=12, weight="bold"), text_color=priority_color, width=80)\
                    .grid(row=0, column=1, padx=5)
                ctk.CTkLabel(row_frame, text=backed_at, font=ctk.CTkFont(size=11), width=150)\
                    .grid(row=0, column=2, padx=5)
                download_btn = ctk.CTkButton(row_frame, text="⬇️ Download", width=70, height=28,
                                             command=lambda p=path: self.download_file(p))
                download_btn.grid(row=0, column=3, padx=5, pady=2)

        except Exception as e:
            ctk.CTkLabel(self.files_frame, text=f"Error loading files: {e}", font=ctk.CTkFont(size=12)).pack(pady=20)

    def download_file(self, object_key):
        """Download a file from Backblaze B2 and save locally."""
        try:
            # Create S3 client
            s3_client = boto3.client(
                "s3",
                endpoint_url=Config.B2_ENDPOINT,
                aws_access_key_id=Config.B2_ACCESS_KEY,
                aws_secret_access_key=Config.B2_SECRET_KEY,
                region_name="auto"
            )
            # Ask where to save
            save_path = filedialog.asksaveasfilename(
                title="Save file as",
                initialfile=os.path.basename(object_key),
                defaultextension=".*"
            )
            if not save_path:
                return
            self.set_status(f"Downloading {object_key}...")
            s3_client.download_file(Config.B2_BUCKET, object_key, save_path)
            self.set_status("Download completed")
            messagebox.showinfo("Success", f"File saved to:\n{save_path}")
        except Exception as e:
            messagebox.showerror("Download Error", str(e))
            self.set_status("Download failed")

    def start_backup(self):
        self.start_btn.configure(state="disabled", text="⏳ Backing up...")
        self.progress.start()
        self.set_status("Backup in progress...")
        folder = self.folder_var.get()
        if not folder:
            self.log("❌ Please select a folder first.")
            self.reset_ui()
            return

        thread = threading.Thread(target=self._run_backup, args=(folder,), daemon=True)
        thread.start()

    def _run_backup(self, folder):
        import builtins
        original_print = builtins.print

        def gui_print(*args, **kwargs):
            msg = " ".join(str(a) for a in args)
            self.log(msg)
            original_print(*args, **kwargs)

        builtins.print = gui_print

        try:
            result = asyncio.run(run_backup(folder))
            self.log("\n✅ Backup completed successfully!")
            self.log(f"📊 Statistics:")
            self.log(f"   • Files scanned (changed): {result['total_files_scanned']}")
            self.log(f"   • Duplicates skipped: {result['duplicates_skipped']}")
            self.log(f"   • Uploaded files: {result['uploaded_files']}")
            self.log(f"   • Failed files: {len(result['failed_files'])}")
            self.log(f"   • Duration: {result['duration_seconds']:.2f} seconds")
            self.set_status("Backup completed")
            # Refresh stats and file list after backup
            self.after(0, self.refresh_stats)
            self.after(0, self.refresh_files_list)
        except Exception as e:
            self.log(f"\n❌ Backup failed: {e}")
            self.set_status("Backup failed")
        finally:
            builtins.print = original_print
            self.after(0, self.reset_ui)

    def reset_ui(self):
        self.progress.stop()
        self.progress.set(0)
        self.start_btn.configure(state="normal", text="🚀 Start Backup")
        if self.status_label.cget("text") == "Backup in progress...":
            self.set_status("Ready")

if __name__ == "__main__":
    app = BackupApp()
    app.mainloop()