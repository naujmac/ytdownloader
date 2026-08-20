import customtkinter as ctk
import yt_dlp
import threading
import os
import imageio_ffmpeg
import sys

class YouTubeDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("YouTube Downloader - Alta Qualidade (MP4)")
        self.geometry("600x400")
        self.resizable(False, False)

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.create_widgets()

    def create_widgets(self):
        self.title_label = ctk.CTkLabel(self, text="YouTube Downloader", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(15, 10))

        self.url_entry = ctk.CTkEntry(self, placeholder_text="Cole o link do vídeo ou short do YouTube aqui...", width=450, height=40)
        self.url_entry.pack(pady=5)

        self.folder_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.folder_frame.pack(pady=10, fill="x", padx=75)
        
        self.folder_label = ctk.CTkLabel(self.folder_frame, text="Salvar em:")
        self.folder_label.pack(side="left", padx=(0, 10))
        
        self.downloads_dir = os.path.join(os.path.expanduser('~'), 'Desktop')
        self.folder_var = ctk.StringVar(value=self.downloads_dir)
        
        self.folder_entry = ctk.CTkEntry(self.folder_frame, textvariable=self.folder_var, width=230, state="disabled")
        self.folder_entry.pack(side="left", padx=(0, 10))
        
        self.browse_button = ctk.CTkButton(self.folder_frame, text="Procurar...", width=80, command=self.choose_directory)
        self.browse_button.pack(side="left")

        self.download_button = ctk.CTkButton(self, text="Baixar", command=self.start_download, width=200, height=40, font=ctk.CTkFont(size=16, weight="bold"))
        self.download_button.pack(pady=10)

        self.progress_bar = ctk.CTkProgressBar(self, width=450)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=(10, 5))

        self.status_label = ctk.CTkLabel(self, text="Pronto para baixar", text_color="gray")
        self.status_label.pack(pady=5)

    def choose_directory(self):
        directory = ctk.filedialog.askdirectory(initialdir=self.downloads_dir)
        if directory:
            self.downloads_dir = directory
            self.folder_var.set(self.downloads_dir)

    def start_download(self):
        url = self.url_entry.get()
        if not url:
            self.status_label.configure(text="Por favor, insira um link válido.", text_color="red")
            return
        
        self.status_label.configure(text="Iniciando download...", text_color="white")
        self.download_button.configure(state="disabled")
        self.progress_bar.set(0)
        
        thread = threading.Thread(target=self.download_video, args=(url,), daemon=True)
        thread.start()

    def download_video(self, url):
        try:
            # Obter o caminho do ffmpeg interno para o yt-dlp usar
            ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

            ydl_opts = {
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                'format_sort': ['vcodec:h264', 'res:1080', 'ext:mp4:m4a'],
                'outtmpl': os.path.join(self.downloads_dir, '%(title)s.%(ext)s'),
                'ffmpeg_location': ffmpeg_path,
                'progress_hooks': [self.my_hook],
                'merge_output_format': 'mp4',
                'quiet': True,
                'no_warnings': True,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                
            self.status_label.configure(text=f"Download concluído! Salvo na pasta escolhida.", text_color="green")
        except Exception as e:
            self.status_label.configure(text=f"Erro: {str(e)[:50]}...", text_color="red")
            print(e)
        finally:
            self.download_button.configure(state="normal")
            
    def my_hook(self, d):
        if d['status'] == 'downloading':
            try:
                total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate')
                downloaded_bytes = d.get('downloaded_bytes', 0)
                if total_bytes:
                    percentage = downloaded_bytes / total_bytes
                    self.progress_bar.set(percentage)
                    
                    percent_str = f"{percentage*100:.1f}%"
                    speed = d.get('_speed_str', 'N/A').strip()
                    eta = d.get('_eta_str', 'N/A').strip()
                    
                    self.status_label.configure(text=f"Baixando: {percent_str} | Vel: {speed} | Resta: {eta}", text_color="orange")
            except Exception:
                pass
        elif d['status'] == 'finished':
            self.status_label.configure(text="Processando arquivo de vídeo e áudio...", text_color="orange")
            self.progress_bar.set(1)

if __name__ == "__main__":
    app = YouTubeDownloaderApp()
    app.mainloop()
