"""
Word 文档生成服务
将 OCR 结果转换为 Word 文档，保持排版
"""
from pathlib import Path
from typing import List, Dict
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import math


class WordService:
    """Word 文档生成服务"""
    
    def __init__(self):
        """初始化 Word 服务"""
        self.default_font_size = 11
        self.default_font_name = "宋体"
    
    def create_word_document(
        self,
        ocr_results: List[Dict],
        output_path: Path
    ):
        """
        根据 OCR 结果创建 Word 文档
        
        参数:
        - ocr_results: OCR 识别结果列表
        - output_path: 输出文件路径
        """
        # 创建文档
        doc = Document()
        
        if not ocr_results:
            doc.add_paragraph("未识别到文字内容")
            doc.save(str(output_path))
            return
        
        # 按 Y 坐标排序，从上到下处理
        sorted_results = sorted(
            ocr_results,
            key=lambda x: (x['position']['y'], x['position']['x'])
        )
        
        # 分组处理：将相近 Y 坐标的文字归为同一行
        lines = self._group_into_lines(sorted_results)
        
        # 生成文档内容
        current_y = None
        for line in lines:
            # 检查是否需要新段落（Y 坐标变化较大）
            line_y = line[0]['position']['y']
            if current_y is None or abs(line_y - current_y) > 20:
                # 创建新段落
                paragraph = doc.add_paragraph()
                current_y = line_y
            else:
                # 使用当前段落
                paragraph = doc.paragraphs[-1]
            
            # 添加文字内容
            line_text = ' '.join([item['text'] for item in line])
            
            # 设置段落格式
            paragraph_format = paragraph.paragraph_format
            paragraph_format.space_before = Pt(6)
            paragraph_format.space_after = Pt(6)
            
            # 添加文字
            run = paragraph.add_run(line_text)
            run.font.size = Pt(self.default_font_size)
            run.font.name = self.default_font_name
            
            # 根据置信度调整格式（低置信度可以用不同颜色标记）
            avg_confidence = sum(item['confidence'] for item in line) / len(line)
            if avg_confidence < 0.7:
                run.font.color.rgb = RGBColor(128, 128, 128)  # 灰色标记低置信度
        
        # 保存文档
        doc.save(str(output_path))
    
    def _group_into_lines(self, ocr_results: List[Dict], y_threshold: int = 15) -> List[List[Dict]]:
        """
        将 OCR 结果按行分组
        
        参数:
        - ocr_results: OCR 结果列表
        - y_threshold: Y 坐标阈值，小于此值的视为同一行
        
        返回:
        - 分组后的结果，每行一个列表
        """
        if not ocr_results:
            return []
        
        lines = []
        current_line = [ocr_results[0]]
        
        for i in range(1, len(ocr_results)):
            current_y = current_line[-1]['position']['y']
            next_y = ocr_results[i]['position']['y']
            
            # 如果 Y 坐标相近，视为同一行
            if abs(next_y - current_y) <= y_threshold:
                current_line.append(ocr_results[i])
            else:
                # 新的一行
                # 对当前行按 X 坐标排序
                current_line.sort(key=lambda x: x['position']['x'])
                lines.append(current_line)
                current_line = [ocr_results[i]]
        
        # 添加最后一行
        if current_line:
            current_line.sort(key=lambda x: x['position']['x'])
            lines.append(current_line)
        
        return lines
    
    def create_word_with_layout(
        self,
        ocr_results: List[Dict],
        output_path: Path,
        page_width: float = 0,
        page_height: float = 0
    ):
        """
        创建保持更精确排版的 Word 文档（高级版本）
        
        参数:
        - ocr_results: OCR 识别结果
        - output_path: 输出路径
        - page_width: 页面宽度（像素）
        - page_height: 页面高度（像素）
        """
        doc = Document()
        
        # 设置页面大小（A4）
        section = doc.sections[0]
        section.page_width = Inches(8.27)  # A4 宽度
        section.page_height = Inches(11.69)  # A4 高度
        
        if not ocr_results:
            doc.add_paragraph("未识别到文字内容")
            doc.save(str(output_path))
            return
        
        # 按位置排序
        sorted_results = sorted(
            ocr_results,
            key=lambda x: (x['position']['y'], x['position']['x'])
        )
        
        # 分组为段落和行
        lines = self._group_into_lines(sorted_results)
        
        # 检测段落间距
        paragraphs = self._detect_paragraphs(lines)
        
        # 生成文档
        for para_lines in paragraphs:
            paragraph = doc.add_paragraph()
            
            for line in para_lines:
                line_text = ' '.join([item['text'] for item in line])
                run = paragraph.add_run(line_text + ' ')
                run.font.size = Pt(self.default_font_size)
                run.font.name = self.default_font_name
            
            # 设置段落格式
            paragraph_format = paragraph.paragraph_format
            paragraph_format.space_before = Pt(6)
            paragraph_format.space_after = Pt(6)
        
        doc.save(str(output_path))
    
    def _detect_paragraphs(
        self,
        lines: List[List[Dict]],
        y_threshold: int = 30
    ) -> List[List[List[Dict]]]:
        """
        检测段落（行间距较大的地方分段）
        
        参数:
        - lines: 行列表
        - y_threshold: 行间距阈值
        
        返回:
        - 段落列表，每个段落包含多行
        """
        if not lines:
            return []
        
        paragraphs = []
        current_paragraph = [lines[0]]
        
        for i in range(1, len(lines)):
            prev_y = lines[i-1][-1]['position']['y'] + lines[i-1][-1]['position']['height']
            curr_y = lines[i][0]['position']['y']
            
            # 如果行间距较大，开始新段落
            if curr_y - prev_y > y_threshold:
                paragraphs.append(current_paragraph)
                current_paragraph = [lines[i]]
            else:
                current_paragraph.append(lines[i])
        
        if current_paragraph:
            paragraphs.append(current_paragraph)
        
        return paragraphs

