#!/usr/bin/env python3
"""
OFD转PDF转换器
支持拖拽OFD文件到控制台窗口进行转换
"""

import os
import sys
import time
from pathlib import Path
import logging

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('ofd_converter.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

try:
    import ofd_parser
    from ofd_parser import OFDParser
except ImportError:
    logger.error("未找到ofdparser库，正在尝试安装...")
    try:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "ofdparser"])
        import ofd_parser
        from ofd_parser import OFDParser
        logger.info("ofdparser库安装成功")
    except Exception as e:
        logger.error(f"安装ofdparser库失败: {e}")
        logger.info("请手动安装: pip install ofdparser")
        sys.exit(1)

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    from PIL import Image
except ImportError:
    logger.error("缺少必要的依赖库，正在安装...")
    try:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab", "pillow"])
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        from PIL import Image
        logger.info("依赖库安装成功")
    except Exception as e:
        logger.error(f"安装依赖库失败: {e}")
        logger.info("请手动安装: pip install reportlab pillow")
        sys.exit(1)

class OFDToPDFConverter:
    def __init__(self):
        self.supported_extensions = {'.ofd'}
    
    def ofd_to_images(self, ofd_path):
        """将OFD文件转换为图像列表"""
        try:
            logger.info(f"正在解析OFD文件: {ofd_path}")
            ofd_parser = OFDParser(ofd_path)
            doc = ofd_parser.get_document()
            
            images = []
            for page_index in range(len(doc.get_pages())):
                try:
                    # 获取页面图像
                    page_image = doc.get_page(page_index).to_image()
                    images.append(page_image)
                    logger.info(f"已处理第 {page_index + 1} 页")
                except Exception as e:
                    logger.error(f"处理第 {page_index + 1} 页时出错: {e}")
                    continue
            
            return images
        except Exception as e:
            logger.error(f"解析OFD文件失败: {e}")
            return []
    
    def images_to_pdf(self, images, pdf_path):
        """将图像列表转换为PDF文件"""
        try:
            if not images:
                logger.error("没有可转换的图像")
                return False
            
            c = canvas.Canvas(pdf_path, pagesize=A4)
            
            for i, image in enumerate(images):
                try:
                    # 如果图像是PIL Image对象，直接使用
                    if isinstance(image, Image.Image):
                        img = image
                    else:
                        # 尝试转换为PIL Image
                        img = Image.open(image) if isinstance(image, str) else Image.fromarray(image)
                    
                    # 调整图像大小以适应A4页面
                    img_width, img_height = img.size
                    a4_width, a4_height = A4
                    
                    # 计算缩放比例
                    scale_x = a4_width / img_width
                    scale_y = a4_height / img_height
                    scale = min(scale_x, scale_y)
                    
                    new_width = img_width * scale
                    new_height = img_height * scale
                    
                    # 居中显示
                    x = (a4_width - new_width) / 2
                    y = (a4_height - new_height) / 2
                    
                    # 调整图像大小
                    img_resized = img.resize((int(new_width), int(new_height)), Image.Resampling.LANCZOS)
                    
                    # 转换为ReportLab可用的图像
                    img_reader = ImageReader(img_resized)
                    
                    # 添加图像到PDF
                    c.drawImage(img_reader, x, y, new_width, new_height)
                    c.showPage()
                    
                    logger.info(f"已添加第 {i + 1} 页到PDF")
                    
                except Exception as e:
                    logger.error(f"处理第 {i + 1} 个图像时出错: {e}")
                    continue
            
            c.save()
            logger.info(f"PDF文件已保存: {pdf_path}")
            return True
            
        except Exception as e:
            logger.error(f"创建PDF文件失败: {e}")
            return False
    
    def convert(self, ofd_path, pdf_path=None):
        """主转换函数"""
        try:
            ofd_path = Path(ofd_path)
            
            # 检查文件是否存在
            if not ofd_path.exists():
                logger.error(f"文件不存在: {ofd_path}")
                return False
            
            # 检查文件扩展名
            if ofd_path.suffix.lower() not in self.supported_extensions:
                logger.error(f"不支持的文件格式: {ofd_path.suffix}")
                return False
            
            # 生成输出PDF路径
            if pdf_path is None:
                pdf_path = ofd_path.with_suffix('.pdf')
            
            logger.info(f"开始转换: {ofd_path} -> {pdf_path}")
            
            # 转换过程
            start_time = time.time()
            
            # OFD转图像
            images = self.ofd_to_images(str(ofd_path))
            if not images:
                logger.error("无法从OFD文件中提取图像")
                return False
            
            # 图像转PDF
            success = self.images_to_pdf(images, str(pdf_path))
            
            if success:
                end_time = time.time()
                logger.info(f"转换完成! 耗时: {end_time - start_time:.2f}秒")
                return True
            else:
                logger.error("转换失败")
                return False
                
        except Exception as e:
            logger.error(f"转换过程中发生错误: {e}")
            return False

def main():
    """主函数"""
    print("=" * 60)
    print("OFD转PDF转换器")
    print("=" * 60)
    print("使用方法:")
    print("1. 直接将OFD文件拖拽到本窗口")
    print("2. 按回车键确认转换")
    print("3. 输入 'quit' 或 'exit' 退出程序")
    print("=" * 60)
    
    converter = OFDToPDFConverter()
    
    while True:
        try:
            # 获取用户输入
            user_input = input("\n请拖拽OFD文件到此处或输入文件路径: ").strip('"').strip()
            
            # 检查退出命令
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("感谢使用，再见！")
                break
            
            if not user_input:
                continue
            
            # 转换文件
            if converter.convert(user_input):
                print(f"✓ 转换成功！")
            else:
                print(f"✗ 转换失败，请查看日志文件获取详细信息")
                
        except KeyboardInterrupt:
            print("\n\n程序被用户中断")
            break
        except Exception as e:
            print(f"发生错误: {e}")

if __name__ == "__main__":
    main()