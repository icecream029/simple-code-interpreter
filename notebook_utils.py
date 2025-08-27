import nbformat
from nbformat import v4 as nbf
import os
import base64
import pandas as pd

class NotebookWriter:
    """
    一个用于创建和写入Jupyter Notebook文件的工具类。
    """
    def __init__(self, notebook_path):
        """
        初始化Notebook写入器。
        :param notebook_path: 要创建或更新的 .ipynb 文件的路径。
        """
        self.notebook_path = notebook_path
        if not self.notebook_path.endswith('.ipynb'):
            self.notebook_path += '.ipynb'
        
        if os.path.exists(self.notebook_path):
            with open(self.notebook_path, 'r', encoding='utf-8') as f:
                self.nb = nbformat.read(f, as_version=4)
        else:
            self.nb = nbf.new_notebook()

    def save(self):
        """将当前的notebook内容写入文件。"""
        with open(self.notebook_path, 'w', encoding='utf-8') as f:
            nbformat.write(self.nb, f)

    def add_markdown_cell(self, text):
        """
        向notebook中添加一个Markdown单元格。
        :param text: Markdown单元格的内容。
        """
        self.nb['cells'].append(nbf.new_markdown_cell(text))
        self.save()

    def add_code_cell(self, code, output=None, error=None, image_path=None):
        """
        向notebook中添加一个代码单元格，并可选择性地附加输出。
        :param code: 代码字符串。
        :param output: 代码的标准输出结果。
        :param error: 代码的错误信息。
        :param image_path: 要嵌入的图片的路径。
        """
        code_cell = nbf.new_code_cell(source=code)
        
        outputs = []
        if output is not None:
            # 安全地将输出转换为字符串
            output_text = ""
            try:
                if isinstance(output, (pd.DataFrame, pd.Series)):
                    output_text = output.to_string()
                else:
                    output_text = str(output)
            except Exception:
                 # 捕获可能的 "truth value of a Series is ambiguous" 错误
                 output_text = str(output)

            outputs.append(nbf.new_output(
                output_type='stream',
                name='stdout',
                text=output_text
            ))
        
        if error:
            outputs.append(nbf.new_output(
                output_type='error',
                ename='Error',
                evalue='',
                traceback=[str(error)]
            ))
            
        if image_path and os.path.exists(image_path):
            try:
                with open(image_path, "rb") as image_file:
                    encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
                
                mime_type = 'image/png' # 假设是png，可以根据需要扩展
                outputs.append(nbf.new_output(
                    output_type='display_data',
                    data={mime_type: encoded_string}
                ))
            except Exception as e:
                print(f"无法读取或编码图片: {e}")

        code_cell['outputs'] = outputs
        self.nb['cells'].append(code_cell)
        self.save()