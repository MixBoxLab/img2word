"""
FastAPI Web 服务主应用
实现图片/PDF OCR 转 Word 文档功能
"""
import os
import uuid
import aiofiles
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from services.ocr_service import OCRService
from services.word_service import WordService
from utils.file_handler import FileHandler

app = FastAPI(
    title="OCR to Word API",
    description="上传图片或PDF，通过OCR转换为Word文档并保持排版",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化服务
ocr_service = OCRService()
word_service = WordService()
file_handler = FileHandler()

# 创建必要的目录
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


@app.get("/")
async def root():
    """根路径，返回 API 信息"""
    return {
        "message": "OCR to Word API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/api/ocr-to-word",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"}


@app.post("/api/ocr-to-word")
async def ocr_to_word(
    file: UploadFile = File(...),
    language: Optional[str] = "ch"
):
    """
    上传图片或PDF文件，通过OCR转换为Word文档
    
    参数:
    - file: 上传的文件（支持图片格式：jpg, jpeg, png, bmp 和 PDF）
    - language: OCR识别语言，默认为中文(ch)，可选：ch(中文), en(英文), ch_en(中英文)
    
    返回:
    - Word文档下载链接
    """
    try:
        # 验证文件类型
        file_ext = Path(file.filename).suffix.lower()
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.pdf'}
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件类型。支持的格式: {', '.join(allowed_extensions)}"
            )
        
        # 保存上传的文件
        file_id = str(uuid.uuid4())
        upload_path = UPLOAD_DIR / f"{file_id}{file_ext}"
        
        async with aiofiles.open(upload_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # 处理文件（图片或PDF）
        if file_ext == '.pdf':
            # PDF 转图片
            images = file_handler.pdf_to_images(upload_path)
        else:
            # 图片文件
            images = [upload_path]
        
        # OCR 识别
        ocr_results = []
        for img_path in images:
            result = ocr_service.ocr_image(img_path, language=language)
            ocr_results.extend(result)
        
        # 生成 Word 文档
        output_path = OUTPUT_DIR / f"{file_id}.docx"
        word_service.create_word_document(ocr_results, output_path)
        
        # 清理上传的文件
        if upload_path.exists():
            upload_path.unlink()
        
        # 返回 Word 文档
        return FileResponse(
            path=output_path,
            filename=f"{Path(file.filename).stem}.docx",
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

