import os
from datetime import datetime

def get_unique_filename(base_path, filename):
    os.makedirs(base_path, exist_ok=True)
    file_path = os.path.join(base_path, filename)
    if not os.path.exists(file_path):
        return file_path
    name_parts = filename.rsplit('.', 1)
    base_name = name_parts[0]
    ext = '.' + name_parts[1] if len(name_parts) > 1 else ''
    counter = 1
    while True:
        new = f"{base_name}_{counter:02d}{ext}"
        new_path = os.path.join(base_path, new)
        if not os.path.exists(new_path):
            return new_path
        counter += 1

def format_time(dt: datetime):
    return dt.strftime('%H:%M:%S')
