"""
使用python-pptx生成答辩PPT
需要先安装：pip install python-pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def create_presentation():
    # 创建演示文稿
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # 定义颜色
    DARK_BLUE = RGBColor(44, 62, 80)      # #2C3E50
    LIGHT_BLUE = RGBColor(52, 152, 219)   # #3498DB
    RED = RGBColor(231, 76, 60)           # #E74C3C
    
    # 第1页：封面
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白布局
    
    # 标题
    title_box = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(1))
    title_frame = title_box.text_frame
    title_frame.text = "教务综合管理系统"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(48)
    title_para.font.bold = True
    title_para.font.color.rgb = DARK_BLUE
    title_para.alignment = PP_ALIGN.CENTER
    
    # 副标题
    subtitle_box = slide.shapes.add_textbox(Inches(1), Inches(3.5), Inches(8), Inches(0.5))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "基于Flask的Web应用开发与实现"
    subtitle_para = subtitle_frame.paragraphs[0]
    subtitle_para.font.size = Pt(24)
    subtitle_para.font.color.rgb = LIGHT_BLUE
    subtitle_para.alignment = PP_ALIGN.CENTER
    
    # 作者信息
    author_box = slide.shapes.add_textbox(Inches(1), Inches(5), Inches(8), Inches(1))
    author_frame = author_box.text_frame
    author_frame.text = "答辩人：[你的姓名]\n指导教师：[教师姓名]\n日期：2025年11月"
    author_para = author_frame.paragraphs[0]
    author_para.font.size = Pt(18)
    author_para.alignment = PP_ALIGN.CENTER
    
    # 第2页：目录
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "目录"
    title.text_frame.paragraphs[0].font.size = Pt(36)
    title.text_frame.paragraphs[0].font.color.rgb = DARK_BLUE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "1. 项目背景与意义"
    
    for item in ["2. 技术选型与架构", "3. 系统功能实现", "4. 数据结构设计", 
                 "5. 系统部署与测试", "6. 待开发功能", "7. 总结与展望"]:
        p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(24)
        p.level = 0
    
    # 第3页：项目背景
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "项目背景"
    title.text_frame.paragraphs[0].font.size = Pt(36)
    title.text_frame.paragraphs[0].font.color.rgb = DARK_BLUE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "研究背景"
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.size = Pt(24)
    
    for item in ["传统教务管理效率低下", "信息化管理需求迫切", "多角色协同管理复杂"]:
        p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(20)
        p.level = 1
    
    p = tf.add_paragraph()
    p.text = "项目目标"
    p.font.bold = True
    p.font.size = Pt(24)
    p.level = 0
    
    for item in ["实现教务信息数字化管理", "提供多角色权限控制", 
                 "支持移动端访问", "保证数据安全可靠"]:
        p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(20)
        p.level = 1
    
    # 第4页：技术选型
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "技术选型"
    title.text_frame.paragraphs[0].font.size = Pt(36)
    title.text_frame.paragraphs[0].font.color.rgb = DARK_BLUE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "后端技术栈"
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.size = Pt(24)
    
    for item in ["Flask 3.0.0 - Web框架", "Flask-Login - 用户认证", 
                 "Flask-SQLAlchemy - ORM框架", "SQLite - 数据库"]:
        p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(18)
        p.level = 1
    
    p = tf.add_paragraph()
    p.text = "前端技术栈"
    p.font.bold = True
    p.font.size = Pt(24)
    p.level = 0
    
    for item in ["Bootstrap 5 - UI框架", "Bootstrap Icons - 图标库", 
                 "JavaScript - 交互逻辑", "Jinja2 - 模板引擎"]:
        p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(18)
        p.level = 1
    
    # 第5页：系统架构
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    title = slide.shapes.title
    title.text = "系统架构 - MVC模式"
    title.text_frame.paragraphs[0].font.size = Pt(36)
    title.text_frame.paragraphs[0].font.color.rgb = DARK_BLUE
    
    # 添加架构说明
    left = Inches(1)
    top = Inches(2)
    width = Inches(8)
    height = Inches(4)
    
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.text = "视图层 (View)\ntemplates/ - Jinja2模板\nstatic/ - CSS/JS/Images"
    p = tf.add_paragraph()
    p.text = "\n控制器层 (Controller)\napp.py - 主应用\nroutes/ - 路由蓝图"
    p = tf.add_paragraph()
    p.text = "\n模型层 (Model)\nmodels.py - 数据模型\nSQLite数据库"
    
    for paragraph in tf.paragraphs:
        paragraph.font.size = Pt(20)
        paragraph.alignment = PP_ALIGN.CENTER
    
    # 继续添加更多页面...
    # 这里只展示前5页，完整版需要添加所有26页
    
    # 保存演示文稿
    prs.save('教务管理系统答辩.pptx')
    print('✓ PPT已生成：教务管理系统答辩.pptx')

if __name__ == '__main__':
    try:
        create_presentation()
    except ImportError:
        print('✗ 请先安装python-pptx库：')
        print('  pip install python-pptx')
    except Exception as e:
        print(f'✗ 生成失败：{str(e)}')
