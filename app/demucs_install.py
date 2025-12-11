import subprocess, sys, threading
from pathlib import Path
import os

FLAG = Path.home() / '.demucs_installed_flag_mid'

class DemucsInstaller:
    def __init__(self, logger):
        self._logger = logger
        self._available = False
        self._checked = False
        self._lock = threading.Lock()

    def log(self, msg):
        if callable(self._logger):
            self._logger(msg)

    def is_available(self):
        return self._available

    def check_demucs_cmd(self):
        try:
            subprocess.run(['demucs','--version'], capture_output=True, timeout=5, check=True)
            return True
        except Exception:
            return False

    def check_and_install(self):
        # guard multiple threads/processes with a simple file-flag and a lock
        with self._lock:
            if self._checked:
                return
            self._checked = True

            # If flag file exists, assume installed
            if FLAG.exists():
                self._available = True
                self.log('✓ Demucs 已就绪（flag）')
                return

            if self.check_demucs_cmd():
                self._available = True
                FLAG.write_text('ok')
                self.log('✓ Demucs 已就绪（命令检测）')
                return

            # try to install; do it in-process (not blocking UI thanks to caller thread)
            self.log('⏳ 正在安装 Demucs — 可能需要几分钟...')
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'demucs', '-U', '--quiet'])
                self._available = True
                FLAG.write_text('ok')
                self.log('✓ Demucs 安装成功')
            except Exception as e:
                self._available = False
                self.log('❌ Demucs 安装失败: ' + str(e))
