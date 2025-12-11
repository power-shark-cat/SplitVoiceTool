import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading
import sys
import os
from pathlib import Path
from app.demucs_install import DemucsInstaller
from app.separator import Separator
from app.utils import format_time

# PyInstaller child process guard
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    if os.environ.get('PYI_CHILD', '0') == '1':
        sys.exit(0)


class AppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title('Audio Separator - 音频分离工具')
        self.audio_file = ''
        self.output_dir = ''
        self.installer = DemucsInstaller(self.log)
        self.separator = Separator(self.log, self.update_progress, self.on_finished)

        self.start_button = None
        self.progress_var = tk.DoubleVar(value=0)

        self._build_ui()
        self.root.after(100, lambda: threading.Thread(
            target=self.installer.check_and_install, daemon=True).start())

    def _build_ui(self):
        self.root.geometry('900x600')
        self.root.configure(bg='#2b2b2b')

        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left = tk.Frame(main_frame, bg='#3c3c3c', width=600)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        right = tk.Frame(main_frame, bg='#3c3c3c', width=280)
        right.pack(side=tk.RIGHT, fill=tk.Y)

        # 日志面板
        log_frame = tk.LabelFrame(left, text='📋 处理日志',
                                  bg='#3c3c3c', fg='#e0e0e0')
        log_frame.pack(fill=tk.BOTH, expand=True)
        self.log_text = scrolledtext.ScrolledText(
            log_frame, bg='#2b2b2b', fg='#e0e0e0', font=('Courier New', 9),
            wrap=tk.WORD, insertbackground='#0d7377'
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.log('系统就绪，等待输入...')

        # 文件选择
        file_frame = tk.LabelFrame(
            right, text='📁 输入文件', bg='#3c3c3c', fg='#e0e0e0')
        file_frame.pack(fill=tk.X, padx=5, pady=5)
        self.file_label = tk.Label(
            file_frame, text='未选择文件', bg='#4a4a4a', fg='#999999', anchor='w')
        self.file_label.pack(fill=tk.X, padx=5, pady=5)
        btn_select = tk.Button(
            file_frame, text='选择文件', command=self.select_file,
            bg='#0d7377', fg='white', relief=tk.FLAT)
        btn_select.pack(fill=tk.X, padx=5, pady=(0, 10))

        # 输出目录
        out_frame = tk.LabelFrame(
            right, text='💾 输出目录', bg='#3c3c3c', fg='#e0e0e0')
        out_frame.pack(fill=tk.X, padx=5, pady=5)
        self.output_label = tk.Label(
            out_frame, text='separated_audio', bg='#4a4a4a',
            fg='#999999', anchor='w')
        self.output_label.pack(fill=tk.X, padx=5, pady=5)
        btn_out = tk.Button(
            out_frame, text='选择目录', command=self.select_output,
            bg='#0d7377', fg='white', relief=tk.FLAT)
        btn_out.pack(fill=tk.X, padx=5, pady=(0, 10))

        # 开始按钮
        self.start_button = tk.Button(
            right, text='▶️ 开始分离', command=self.start,
            bg='#0d7377', fg='white', relief=tk.FLAT)
        self.start_button.pack(fill=tk.X, padx=5, pady=(20, 5))

        # 清空日志
        btn_clear = tk.Button(
            right, text='🗑️ 清空日志', command=self.clear_log,
            bg='#4a4a4a', fg='white', relief=tk.FLAT)
        btn_clear.pack(fill=tk.X, padx=5, pady=5)

        # 进度条
        progress_frame = tk.LabelFrame(
            right, text='🔧 进度', bg='#3c3c3c', fg='#e0e0e0')
        progress_frame.pack(fill=tk.X, padx=5, pady=10)

        self.progress = tk.Canvas(
            progress_frame, bg='#4a4a4a', height=20, highlightthickness=0)
        self.progress.pack(fill=tk.X, padx=5, pady=10)

    # --- UI 工具 ---
    def update_progress(self, value):
        value = max(0, min(100, value))
        width = self.progress.winfo_width()
        fill_w = (value / 100) * width

        self.progress.delete("bar")
        self.progress.create_rectangle(
            0, 0, fill_w, 20, fill="#0d7377", outline="", tags="bar")
        self.progress.update()

    def on_finished(self, success: bool):
        self.start_button.config(state=tk.NORMAL)

    def log(self, msg):
        from datetime import datetime
        ts = format_time(datetime.now())
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f'[{ts}] {msg}\n')
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()

    def clear_log(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

    # --- 事件 ---
    def select_file(self):
        path = filedialog.askopenfilename(
            title='选择音频文件',
            filetypes=[('音频文件', '*.mp3 *.wav *.flac *.m4a'), ('所有文件', '*.*')])
        if path:
            self.audio_file = path
            self.file_label.config(text=os.path.basename(path), fg='#e0e0e0')
            self.log(f'已选择文件: {os.path.basename(path)}')

    def select_output(self):
        folder = filedialog.askdirectory(title='选择输出目录')
        if folder:
            self.output_dir = folder
            self.output_label.config(text=folder, fg='#e0e0e0')
            self.log(f'已选择输出目录: {folder}')

    def start(self):
        if not self.audio_file:
            messagebox.showwarning('警告', '请先选择音频文件！')
            return

        if not self.installer.is_available():
            messagebox.showwarning('警告', 'Demucs 尚未准备就绪，请稍候...')
            return

        # 禁用
        self.start_button.config(state=tk.DISABLED)

        out = self.output_dir or 'separated_audio'
        threading.Thread(
            target=self.separator.separate,
            args=(self.audio_file, out),
            daemon=True
        ).start()


def run_app():
    root = tk.Tk()
    app = AppGUI(root)
    root.mainloop()
