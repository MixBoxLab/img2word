"""
配置文件
"""
import os
from pathlib import Path

# 基础配置
BASE_DIR = Path(__file__).parent

# 目录配置
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"

# OCR 配置
OCR_CONFIG = {
    "use_gpu": os.getenv("USE_GPU", "false").lower() == "true",
    "lang": "ch",  # 默认中文
    "use_angle_cls": True,
    "show_log": False
}

# PDF 转图片配置
PDF_CONFIG = {
    "dpi": 200,  # 分辨率，越高越清晰但处理越慢
    "fmt": "png"
}

# Word 文档配置
WORD_CONFIG = {
    "default_font_size": 11,
    "default_font_name": "宋体",
    "line_spacing_threshold": 15,  # 行间距阈值（像素）
    "paragraph_spacing_threshold": 30  # 段落间距阈值（像素）
}

# API 配置
API_CONFIG = {
    "max_file_size": 50 * 1024 * 1024,  # 50MB
    "allowed_extensions": {'.jpg', '.jpeg', '.png', '.bmp', '.pdf'},
    "host": "0.0.0.0",
    "port": 8000
}

