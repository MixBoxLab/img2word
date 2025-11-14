# OCR to Word API

基于 FastAPI 的 OCR 转 Word 文档服务，支持上传图片或 PDF 文件，通过 OCR 识别转换为 Word 文档，并尽可能保持原有排版。

## 功能特性

- ✅ 支持多种图片格式：JPG、JPEG、PNG、BMP
- ✅ 支持 PDF 文件（自动转换为图片处理）
- ✅ 使用 PaddleOCR 进行高精度文字识别
- ✅ 支持中文、英文识别
- ✅ 保持文档排版结构（段落、行间距等）
- ✅ RESTful API 接口
- ✅ 自动文件清理

## 技术栈

- **FastAPI**: 现代、快速的 Web 框架
- **PaddleOCR**: 百度开源 OCR 工具，支持中英文识别
- **python-docx**: Word 文档生成
- **pdf2image**: PDF 转图片
- **Pillow**: 图片处理

## 安装步骤

### 1. 安装系统依赖

#### macOS
```bash
# 安装 poppler（PDF 转图片需要）
brew install poppler

# 安装 Tesseract（可选，PaddleOCR 不需要）
# brew install tesseract
```

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

#### Windows
下载并安装 [Poppler for Windows](http://blog.alivate.com.au/poppler-windows/)

### 2. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

**注意**: PaddleOCR 首次运行时会自动下载模型文件，请确保网络连接正常。

## 使用方法

### 启动服务

```bash
python main.py
```

或者使用 uvicorn：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后，访问：
- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

### API 接口

#### POST /api/ocr-to-word

上传图片或 PDF 文件，转换为 Word 文档。

**请求参数：**
- `file` (file): 上传的文件（支持 jpg, jpeg, png, bmp, pdf）
- `language` (string, 可选): OCR 识别语言，默认为 "ch"
  - `ch`: 中文
  - `en`: 英文
  - `ch_en`: 中英文混合

**响应：**
- 返回 Word 文档文件（.docx）

**示例（使用 curl）：**

```bash
# 上传图片
curl -X POST "http://localhost:8000/api/ocr-to-word?language=ch" \
  -F "file=@/path/to/your/image.jpg" \
  --output result.docx

# 上传 PDF
curl -X POST "http://localhost:8000/api/ocr-to-word?language=ch" \
  -F "file=@/path/to/your/document.pdf" \
  --output result.docx
```

**示例（使用 Python requests）：**

```python
import requests

url = "http://localhost:8000/api/ocr-to-word"
files = {"file": open("image.jpg", "rb")}
params = {"language": "ch"}

response = requests.post(url, files=files, params=params)

with open("output.docx", "wb") as f:
    f.write(response.content)
```

**示例（使用 JavaScript fetch）：**

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/api/ocr-to-word?language=ch', {
  method: 'POST',
  body: formData
})
.then(response => response.blob())
.then(blob => {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'result.docx';
  a.click();
});
```

## 项目结构

```
img2doc/
├── main.py                 # FastAPI 主应用
├── requirements.txt        # Python 依赖
├── README.md              # 项目说明
├── services/              # 服务模块
│   ├── __init__.py
│   ├── ocr_service.py     # OCR 识别服务
│   └── word_service.py    # Word 文档生成服务
├── utils/                 # 工具模块
│   ├── __init__.py
│   └── file_handler.py    # 文件处理工具
├── uploads/               # 上传文件临时目录（自动创建）
└── outputs/               # 输出文件目录（自动创建）
```

## 配置说明

### OCR 配置

在 `services/ocr_service.py` 中可以调整 OCR 参数：

- `use_gpu`: 是否使用 GPU（如果有 GPU 可设置为 True）
- `lang`: 默认识别语言
- `use_angle_cls`: 是否启用文字方向分类

### Word 文档配置

在 `services/word_service.py` 中可以调整 Word 文档格式：

- `default_font_size`: 默认字体大小
- `default_font_name`: 默认字体名称

## 性能优化建议

1. **GPU 加速**: 如果有 NVIDIA GPU，可以安装 GPU 版本的 PaddlePaddle 以提升 OCR 速度
2. **批量处理**: 对于多页 PDF，可以考虑异步处理或批量接口
3. **缓存机制**: 可以添加 Redis 缓存已处理的文件
4. **文件清理**: 定期清理 `uploads/` 和 `outputs/` 目录

## 常见问题

### Q: PDF 转换失败？
A: 确保已安装 poppler 工具。macOS: `brew install poppler`，Linux: `sudo apt-get install poppler-utils`

### Q: OCR 识别准确率不高？
A: 
- 确保图片清晰度足够
- 尝试调整图片分辨率（PDF 转图片时的 dpi 参数）
- 选择正确的语言参数

### Q: 排版保持不理想？
A: 当前版本使用基础的排版保持算法。如需更精确的排版，可以考虑：
- 集成 layoutparser 进行版面分析
- 使用表格检测算法识别表格
- 调整行间距和段落检测阈值

### Q: 内存占用过高？
A: 
- 处理大文件时，可以考虑分批处理
- 及时清理临时文件
- 使用流式处理而非一次性加载所有内容

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

