"""
文件处理工具模块
处理图片和 PDF 文件
"""
from pathlib import Path
from pdf2image import convert_from_path
from PIL import Image
import tempfile
import os


class FileHandler:
    """文件处理工具类"""
    
    def __init__(self):
        """初始化文件处理器"""
        pass
    
    def pdf_to_images(self, pdf_path: Path, dpi: int = 200) -> list:
        """
        将 PDF 文件转换为图片列表
        
        参数:
        - pdf_path: PDF 文件路径
        - dpi: 图片分辨率，默认 200
        
        返回:
        - 图片路径列表
        """
        try:
            # 转换 PDF 为图片
            images = convert_from_path(
                str(pdf_path),
                dpi=dpi,
                fmt='png'
            )
            
            # 保存临时图片文件
            image_paths = []
            temp_dir = Path(tempfile.gettempdir())
            
            for i, image in enumerate(images):
                temp_image_path = temp_dir / f"pdf_page_{i}_{pdf_path.stem}.png"
                image.save(temp_image_path, 'PNG')
                image_paths.append(temp_image_path)
            
            return image_paths
        
        except Exception as e:
            raise Exception(f"PDF 转图片失败: {str(e)}")
    
    def validate_image(self, image_path: Path) -> bool:
        """
        验证图片文件是否有效
        
        参数:
        - image_path: 图片路径
        
        返回:
        - 是否有效
        """
        try:
            with Image.open(image_path) as img:
                img.verify()
            return True
        except Exception:
            return False
    
    def get_image_info(self, image_path: Path) -> dict:
        """
        获取图片信息
        
        参数:
        - image_path: 图片路径
        
        返回:
        - 图片信息字典
        """
        try:
            with Image.open(image_path) as img:
                return {
                    'width': img.width,
                    'height': img.height,
                    'format': img.format,
                    'mode': img.mode
                }
        except Exception as e:
            raise Exception(f"获取图片信息失败: {str(e)}")
    
    def cleanup_temp_files(self, file_paths: list):
        """
        清理临时文件
        
        参数:
        - file_paths: 文件路径列表
        """
        for file_path in file_paths:
            try:
                if isinstance(file_path, Path) and file_path.exists():
                    file_path.unlink()
            except Exception:
                pass

