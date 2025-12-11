import PyInstaller.__main__
import os
import shutil

EXE_NAME = "音频分离工具"

# 清理旧文件
if os.path.exists("build"):
    shutil.rmtree("build")
if os.path.exists("dist"):
    shutil.rmtree("dist")
if os.path.exists(f"{EXE_NAME}.spec"):
    os.remove(f"{EXE_NAME}.spec")
if os.path.exists(f"{EXE_NAME}.exe"):
    os.remove(f"{EXE_NAME}.exe")

# 调用 PyInstaller
PyInstaller.__main__.run([
    "main.py",
    "--name", EXE_NAME,
    "--onefile",
    "--windowed",
    "--clean",

    # 添加 app 目录（对中度重构结构是必需的）
    "--add-data", "app;app",

    # 指定主目录为输出目录
    "--distpath", ".",
    "--workpath", "build",
    "--specpath", ".",
])

# 删除 build/ 临时文件夹
if os.path.exists("build"):
    shutil.rmtree("build")

print("\n================================")
print(f" 打包完成！生成文件： {EXE_NAME}.exe")
print(" 文件已直接放在项目主目录 ✔")
print("================================\n")
