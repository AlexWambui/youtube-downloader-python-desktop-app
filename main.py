import tkinter
import customtkinter
import yt_dlp
from threading import Thread
import os
from tkinter import filedialog, messagebox

class YouTubeDownloader:
    def __init__(self):
        self.download_thread = None
        self.cancel_download_flag = False
        self.current_ydl = None
        self.download_path = os.path.expanduser("~/Downloads")  # Default path
        
        self.setup_ui()
        
    def setup_ui(self):
        # System settings
        customtkinter.set_appearance_mode("System")
        customtkinter.set_default_color_theme("blue")
        
        # App frame
        self.app = customtkinter.CTk()
        self.app.geometry("800x600")
        self.app.title("YouTube Downloader Pro")
        
        # Title
        title = customtkinter.CTkLabel(self.app, text="YouTube Downloader", font=("Arial", 24, "bold"))
        title.pack(padx=10, pady=10)
        
        # URL Input
        url_label = customtkinter.CTkLabel(self.app, text="YouTube URL:")
        url_label.pack(padx=10, pady=(10, 0))
        
        self.url_var = tkinter.StringVar()
        self.url_entry = customtkinter.CTkEntry(self.app, width=500, height=40, textvariable=self.url_var)
        self.url_entry.pack(padx=10, pady=5)
        
        # Quality Selection Frame
        quality_frame = customtkinter.CTkFrame(self.app)
        quality_frame.pack(padx=10, pady=10, fill="x")
        
        quality_label = customtkinter.CTkLabel(quality_frame, text="Video Quality:", font=("Arial", 14, "bold"))
        quality_label.pack(padx=10, pady=5)
        
        self.quality_var = tkinter.StringVar(value="1080p")
        qualities = ["Best Quality (4K/1080p)", "1080p", "720p", "480p", "360p", "Audio Only (MP3)"]
        self.quality_menu = customtkinter.CTkOptionMenu(quality_frame, values=qualities, variable=self.quality_var)
        self.quality_menu.pack(padx=10, pady=5)
        
        # Save Location Frame
        save_frame = customtkinter.CTkFrame(self.app)
        save_frame.pack(padx=10, pady=10, fill="x")
        
        save_label = customtkinter.CTkLabel(save_frame, text="Save Location:", font=("Arial", 14, "bold"))
        save_label.pack(padx=10, pady=5)
        
        save_path_frame = customtkinter.CTkFrame(save_frame)
        save_path_frame.pack(padx=10, pady=5, fill="x")
        
        self.save_path_var = tkinter.StringVar(value=self.download_path)
        self.save_path_entry = customtkinter.CTkEntry(save_path_frame, width=400, textvariable=self.save_path_var)
        self.save_path_entry.pack(side="left", padx=(0, 5))
        
        self.browse_btn = customtkinter.CTkButton(save_path_frame, text="Browse", width=80, command=self.browse_save_location)
        self.browse_btn.pack(side="left")
        
        # Progress Frame
        progress_frame = customtkinter.CTkFrame(self.app)
        progress_frame.pack(padx=10, pady=10, fill="x")
        
        self.status_label = customtkinter.CTkLabel(progress_frame, text="Ready")
        self.status_label.pack()
        
        self.progress_pct = customtkinter.CTkLabel(progress_frame, text="0%")
        self.progress_pct.pack()
        
        self.progress_bar = customtkinter.CTkProgressBar(progress_frame, width=500)
        self.progress_bar.set(0)
        self.progress_bar.pack(padx=10, pady=5)
        
        # Buttons Frame
        button_frame = customtkinter.CTkFrame(self.app)
        button_frame.pack(padx=10, pady=10)
        
        self.download_btn = customtkinter.CTkButton(button_frame, text="Download", command=self.start_download, width=150)
        self.download_btn.pack(side="left", padx=5)
        
        self.cancel_btn = customtkinter.CTkButton(button_frame, text="Cancel", command=self.cancel_download, 
                                                   fg_color="red", width=150, state="disabled")
        self.cancel_btn.pack(side="left", padx=5)
        
        # Status Label
        self.message_label = customtkinter.CTkLabel(self.app, text="")
        self.message_label.pack(pady=10)
        
    def browse_save_location(self):
        folder = filedialog.askdirectory(initialdir=self.download_path)
        if folder:
            self.download_path = folder
            self.save_path_var.set(folder)
    
    def get_format_string(self):
        quality = self.quality_var.get()
        if quality == "Best Quality (4K/1080p)":
            return 'bestvideo+bestaudio/best'
        elif quality == "1080p":
            return 'bestvideo[height<=1080]+bestaudio/best[height<=1080]'
        elif quality == "720p":
            return 'bestvideo[height<=720]+bestaudio/best[height<=720]'
        elif quality == "480p":
            return 'bestvideo[height<=480]+bestaudio/best[height<=480]'
        elif quality == "360p":
            return 'bestvideo[height<=360]+bestaudio/best[height<=360]'
        elif quality == "Audio Only (MP3)":
            return 'bestaudio/best'
        return 'bestvideo+bestaudio/best'
    
    def update_progress(self, percent, speed=None):
        self.progress_bar.set(percent / 100)
        self.progress_pct.configure(text=f"{percent:.1f}%")
        if speed:
            self.status_label.configure(text=f"Downloading... {speed:.1f} MB/s")
        self.app.update_idletasks()
    
    def progress_hook(self, d):
        if self.cancel_download_flag:
            raise Exception("Download cancelled by user")
            
        if d['status'] == 'downloading':
            if 'total_bytes' in d:
                percent = (d['downloaded_bytes'] / d['total_bytes']) * 100
            elif 'total_bytes_estimate' in d:
                percent = (d['downloaded_bytes'] / d['total_bytes_estimate']) * 100
            else:
                percent = 0
            
            speed = None
            if 'speed' in d and d['speed']:
                speed = d['speed'] / 1024 / 1024
            
            self.app.after(0, self.update_progress, percent, speed)
            
        elif d['status'] == 'finished':
            self.app.after(0, lambda: self.status_label.configure(text="Processing..."))
        
        elif d['status'] == 'error':
            self.app.after(0, lambda: self.message_label.configure(text="Download error!", text_color="red"))
    
    def start_download(self):
        url = self.url_var.get()
        if not url:
            self.message_label.configure(text="Please enter a YouTube URL", text_color="red")
            return
        
        # Reset flags and UI
        self.cancel_download_flag = False
        self.download_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.message_label.configure(text="")
        self.progress_bar.set(0)
        self.progress_pct.configure(text="0%")
        self.status_label.configure(text="Starting...")
        
        # Get format and output template
        format_string = self.get_format_string()
        output_path = os.path.join(self.save_path_var.get(), '%(title)s.%(ext)s')
        
        ydl_opts = {
            'outtmpl': output_path,
            'format': format_string,
            'merge_output_format': 'mp4',
            'progress_hooks': [self.progress_hook],
        }
        
        # For audio only
        if self.quality_var.get() == "Audio Only (MP3)":
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
            ydl_opts['outtmpl'] = output_path.replace('.%(ext)s', '.mp3')
        
        def download():
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    self.current_ydl = ydl
                    ydl.download([url])
                
                if not self.cancel_download_flag:
                    self.app.after(0, lambda: self.message_label.configure(
                        text="✅ Download completed successfully!", text_color="green"
                    ))
                    self.app.after(0, lambda: self.status_label.configure(text="Complete!"))
                    self.app.after(0, lambda: self.progress_bar.set(1.0))
                    self.app.after(0, lambda: self.progress_pct.configure(text="100%"))
                
            except Exception as e:
                if "Cancelled" not in str(e):
                    self.app.after(0, lambda: self.message_label.configure(
                        text=f"❌ Error: {str(e)[:80]}", text_color="red"
                    ))
            finally:
                self.app.after(0, lambda: self.download_btn.configure(state="normal"))
                self.app.after(0, lambda: self.cancel_btn.configure(state="disabled"))
                self.current_ydl = None
        
        self.download_thread = Thread(target=download, daemon=True)
        self.download_thread.start()
    
    def cancel_download(self):
        if self.current_ydl:
            self.cancel_download_flag = True
            self.current_ydl.params['quiet'] = True
            self.status_label.configure(text="Cancelling...")
            self.message_label.configure(text="Cancelling download...", text_color="orange")
            # Note: yt-dlp doesn't support graceful cancellation well
            # The download will stop at next progress hook check
            self.cancel_btn.configure(state="disabled")
    
    def run(self):
        self.app.mainloop()

# Run the app
if __name__ == "__main__":
    app = YouTubeDownloader()
    app.run()