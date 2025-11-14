"""
OCR 服务模块
使用 PaddleOCR 进行文字识别和版面分析
"""
import cv2
import numpy as np
from paddleocr import PaddleOCR
from pathlib import Path
from typing import List, Dict, Tuple


class OCRService:
    """OCR 识别服务"""
    
    def __init__(self):
        """初始化 OCR 引擎"""
        # 初始化 PaddleOCR，支持中英文识别
        # use_angle_cls=True 启用文字方向分类
        # use_gpu=False 使用 CPU（如果有 GPU 可改为 True）
        self.ocr = PaddleOCR(
            use_angle_cls=True,
            lang='ch',  # 中文识别
            use_gpu=False,
            show_log=False
        )
    
    def ocr_image(
        self,
        image_path: Path,
        language: str = "ch"
    ) -> List[Dict]:
        """
        对图片进行 OCR 识别
        
        参数:
        - image_path: 图片路径
        - language: 识别语言
        
        返回:
        - OCR 结果列表，每个元素包含：
          {
            'text': 识别的文字,
            'bbox': 边界框坐标 [(x1,y1), (x2,y2), (x3,y3), (x4,y4)],
            'confidence': 置信度,
            'position': {'x': x坐标, 'y': y坐标, 'width': 宽度, 'height': 高度}
          }
        """
        try:
            # 读取图片
            img = cv2.imread(str(image_path))
            if img is None:
                raise ValueError(f"无法读取图片: {image_path}")
            
            # OCR 识别
            result = self.ocr.ocr(str(image_path), cls=True)
            
            # 解析结果
            ocr_results = []
            if result and result[0]:
                for line in result[0]:
                    if line:
                        bbox = line[0]  # 边界框坐标
                        text_info = line[1]  # (文字, 置信度)
                        
                        text = text_info[0]
                        confidence = text_info[1]
                        
                        # 计算边界框的位置和尺寸
                        x_coords = [point[0] for point in bbox]
                        y_coords = [point[1] for point in bbox]
                        
                        x_min = min(x_coords)
                        y_min = min(y_coords)
                        x_max = max(x_coords)
                        y_max = max(y_coords)
                        
                        ocr_results.append({
                            'text': text,
                            'bbox': bbox,
                            'confidence': confidence,
                            'position': {
                                'x': x_min,
                                'y': y_min,
                                'width': x_max - x_min,
                                'height': y_max - y_min
                            }
                        })
            
            return ocr_results
        
        except Exception as e:
            raise Exception(f"OCR 识别失败: {str(e)}")
    
    def detect_layout(self, image_path: Path) -> Dict:
        """
        检测图片的版面布局（表格、段落等）
        
        参数:
        - image_path: 图片路径
        
        返回:
        - 布局信息字典
        """
        # 这里可以集成 layoutparser 或其他版面分析工具
        # 目前返回基本布局信息
        ocr_results = self.ocr_image(image_path)
        
        # 简单的布局分析：按 Y 坐标排序，识别段落
        sorted_results = sorted(ocr_results, key=lambda x: x['position']['y'])
        
        return {
            'regions': sorted_results,
            'page_width': 0,  # 可以从图片获取
            'page_height': 0
        }

