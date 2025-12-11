import subprocess
import os
import re
import shutil
from pathlib import Path
from app.utils import get_unique_filename


class Separator:
    def __init__(self, logger, progress_callback, finish_callback):
        self.log = logger
        self.update_progress = progress_callback
        self.on_finish = finish_callback

    def separate(self, audio_path, output_dir):
        model = 'mdx_extra'
        self.log(f"开始分离: {os.path.basename(audio_path)}")
        self.log(f"使用模型: {model}")

        os.makedirs(output_dir, exist_ok=True)

        # ---------------------------------------------------
        #   🔥 找到 demucs 可执行路径（支持 exe 环境）
        # ---------------------------------------------------
        demucs_path = shutil.which("demucs")

        if not demucs_path:
            self.log("❌ 未找到 demucs 可执行文件！")
            self.log("请确保系统已安装： pip install demucs")
            self.on_finish(False)
            return

        # 完整命令
        cmd = [
            demucs_path,
            "-n", model,
            "-o", output_dir,
            "--mp3",
            audio_path
        ]

        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="ignore"
            )

            for line in process.stdout:
                if not line:
                    continue

                line = line.strip()
                self.log(line)

                # 进度条解析：格式如 "25%|█████"
                try:
                    match = re.search(r"(\\d+)%\\|", line)
                    if match:
                        percent_str = match.group(1)
                        if percent_str.isdigit():
                            self.update_progress(int(percent_str))
                except:
                    pass

            process.wait()
            self.update_progress(100)

            if process.returncode != 0:
                raise RuntimeError("Demucs 执行失败")

            base = Path(audio_path).stem
            final_dir = os.path.join(output_dir, model, base)

            self.log(f"输出目录: {final_dir}")
            self.log("✓ 分离完成！")

            self.on_finish(True)

        except Exception as e:
            self.log(f"❌ 错误: {str(e)}")
            self.on_finish(False)
