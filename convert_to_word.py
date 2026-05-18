"""
将Markdown文档转换为Word文档
需要安装：pip install python-docx markdown
"""
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re

def convert_md_to_docx(md_file, docx_file):
    """将Markdown文件转换为Word文档"""
    
    # 创建Word文档
    doc = Document()
    
    # 设置默认字体
    style = doc.styles['Normal']
    style.font.name = '微软雅黑'
    style.font.size = Pt(11)
    
    # 读取Markdown文件
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 按行处理
    lines = content.split('\n')
    
    in_code_block = False
    in_table = False
    table_data = []
    
    for line in lines:
        # 代码块
        if line.startswith('```'):
            in_code_block = not in_code_block
            continue
        
        if in_code_block:
            p = doc.add_paragraph(line)
            p.style = 'Normal'
            p.paragraph_format.left_indent = Inches(0.5)
            run = p.runs[0]
            run.font.name = 'Consolas'
            run.font.size = Pt(9)
            continue
        
        # 一级标题
        if line.startswith('# '):
            text = line[2:].strip()
            p = doc.add_heading(text, level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            continue
        
        # 二级标题
        if line.startswith('## '):
            text = line[3:].strip()
            doc.add_heading(text, level=2)
            continue
        
        # 三级标题
        if line.startswith('### '):
            text = line[4:].strip()
            doc.add_heading(text, level=3)
            continue
        
        # 四级标题
        if line.startswith('#### '):
            text = line[5:].strip()
            doc.add_heading(text, level=4)
            continue
        
        # 分隔线
        if line.strip() == '---':
            doc.add_paragraph('_' * 50)
            continue
        
        # 表格
        if '|' in line and not line.startswith('<!--'):
            if not in_table:
                in_table = True
                table_data = []
            
            # 跳过表格分隔行
            if re.match(r'\|[\s\-:]+\|', line):
                continue
            
            # 提取表格数据
            cells = [cell.strip() for cell in line.split('|')[1:-1]]
            table_data.append(cells)
            continue
        else:
            # 表格结束，创建表格
            if in_table and table_data:
                table = doc.add_table(rows=len(table_data), cols=len(table_data[0]))
                table.style = 'Light Grid Accent 1'
                
                for i, row_data in enumerate(table_data):
                    for j, cell_data in enumerate(row_data):
                        cell = table.rows[i].cells[j]
                        cell.text = cell_data
                        
                        # 表头加粗
                        if i == 0:
                            for paragraph in cell.paragraphs:
                                for run in paragraph.runs:
                                    run.font.bold = True
                
                in_table = False
                table_data = []
        
        # 无序列表
        if line.startswith('- '):
            text = line[2:].strip()
            # 处理复选框
            if text.startswith('✅'):
                text = '☑ ' + text[2:].strip()
            elif text.startswith('❌'):
                text = '☐ ' + text[2:].strip()
            elif text.startswith('⏳'):
                text = '◷ ' + text[2:].strip()
            
            p = doc.add_paragraph(text, style='List Bullet')
            continue
        
        # 有序列表
        if re.match(r'^\d+\. ', line):
            text = re.sub(r'^\d+\. ', '', line).strip()
            doc.add_paragraph(text, style='List Number')
            continue
        
        # 普通段落
        if line.strip():
            # 处理粗体
            line = re.sub(r'\*\*(.*?)\*\*', r'\1', line)
            
            # 处理emoji和特殊符号
            line = line.replace('✅', '☑').replace('❌', '☐').replace('⏳', '◷')
            line = line.replace('🔴', '●').replace('🟡', '●').replace('🟢', '○')
            
            p = doc.add_paragraph(line)
    
    # 保存文档
    doc.save(docx_file)
    print(f'✓ Word文档已生成：{docx_file}')

if __name__ == '__main__':
    try:
        md_file = 'docs/教务综合管理系统-设计说明书.md'
        docx_file = 'docs/教务综合管理系统-设计说明书.docx'
        
        if not os.path.exists(md_file):
            print(f'✗ 文件不存在：{md_file}')
        else:
            convert_md_to_docx(md_file, docx_file)
            print(f'\n使用方法：')
            print(f'1. 打开Word文档：{docx_file}')
            print(f'2. 调整格式和样式')
            print(f'3. 保存为最终版本')
    
    except ImportError:
        print('✗ 请先安装python-docx库：')
        print('  pip install python-docx')
    except Exception as e:
        print(f'✗ 转换失败：{str(e)}')
