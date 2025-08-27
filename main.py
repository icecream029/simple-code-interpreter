import pandas as pd
import numpy as np
import os
import traceback
import sys
import json
import re
from llm_adapters import OpenAIAdapter
from notebook_utils import NotebookWriter

# --- API 配置 ---
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
OPENAI_API_KEY = "sk-353925f6501b4c6c980e9b4e15dcb3cb"
MODEL_NAME = "qwen3-coder-480b-a35b-instruct" 


class SimpleCodeInterpreter:
    def __init__(self, csv_path, notebook_path=None):
        """
        初始化代码解释器。
        :param csv_path: 要分析的CSV文件的路径。
        :param notebook_path: (可选) 用于保存对话的Jupyter Notebook的路径。
        """
        self.llm_adapter = self._init_adapter(BASE_URL)
        self.csv_path = csv_path
        self.df = None
        self.history = []
        self.notebook_writer = NotebookWriter(notebook_path) if notebook_path else None

    def _init_adapter(self, base_url):
        """根据配置初始化并返回OpenAI兼容的LLM适配器实例。"""
        # 移除了 MODEL_PROVIDER 检查和 QwenAdapter 相关代码
        # 现在所有模型都通过 OpenAIAdapter 调用

        if not OPENAI_API_KEY :
            print("\033[91m错误: 请在 main.py 文件中设置您的 OPENAI_API_KEY。\033[0m")
            sys.exit(1)
        return OpenAIAdapter(api_key=OPENAI_API_KEY, model_name=MODEL_NAME, base_url=base_url)

    def load_csv(self):
        """加载CSV文件到pandas DataFrame。"""
        try:
            self.df = pd.read_csv(self.csv_path)
            print(f"成功加载CSV文件: {self.csv_path}")
            print("数据前5行预览:")
            print(self.df.head())
            
            # 获取数据的详细信息用于优化prompt
            data_info = self._get_data_info()
            
            system_prompt = f"""
你是专业的数据分析专家，擅长编写高质量的Python代码来解决CSV数据分析问题。

**数据集概览:**
- 文件名: `{os.path.basename(self.csv_path)}`
- 数据形状: {self.df.shape[0]} 行 × {self.df.shape[1]} 列
- 列信息: {data_info['columns_info']}
- 数据样本:
{data_info['sample_data']}

**编程要求:**
1. **数据探索优先**: 在进行分析前，先了解数据的结构和特征
2. **智能数据清洗**:
   - 检查并处理缺失值 (NaN, null, 空字符串)
   - 识别并转换数据类型 (数值列可能包含 '$', '%', ',' 等字符)
   - 处理异常值和重复数据
3. **代码质量标准**:
   - 编写完整、可执行的代码
   - 使用适当的pandas方法 (groupby, agg, merge等)
   - 添加必要的错误处理
   - 变量命名清晰有意义
4. **结果输出规范**:
   - 必须将最终结果赋值给变量 `result`
   - `result` 可以是: DataFrame, Series, 数值, 字符串, 或分析报告
   - 如有可视化需求，保存图表为 `output_plot.png`

**可视化要求 (重要):**
- **主动创建图表**: 对于趋势、分布、比较、关联性分析，主动生成相应图表
- **图表类型选择**:
  * 趋势分析 → 折线图 (plt.plot, plt.line)
  * 分布分析 → 直方图/箱线图 (plt.hist, plt.boxplot)
  * 分类比较 → 柱状图 (plt.bar, plt.barh)
  * 关联分析 → 散点图/热力图 (plt.scatter, sns.heatmap)
- **图表美化**: 添加标题、轴标签、图例，使用合适的颜色和样式
- **字体配置**: 避免字体警告，使用以下智能字体检测：
  ```python
  import matplotlib.font_manager as fm
  available_fonts = [f.name for f in fm.fontManager.ttflist]
  if 'Arial Unicode MS' in available_fonts:
      plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']
  elif 'PingFang SC' in available_fonts:
      plt.rcParams['font.sans-serif'] = ['PingFang SC']
  else:
      plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
      # 使用英文标题: plt.title('Sales Trend Analysis')
  plt.rcParams['axes.unicode_minus'] = False
  ```
- **保存要求**: 使用 `plt.savefig('output_plot.png', dpi=300, bbox_inches='tight')`

**执行环境:**
- 预加载变量: `df` (原始DataFrame), `pd` (pandas)
- 可用库: pandas, numpy, matplotlib, seaborn, matplotlib.pyplot as plt
- 代码通过 `exec()` 执行，请确保代码完整性

**禁止事项:**
- 不使用 `print()` 函数输出
- 不返回未经处理的原始数据子集
- 不使用可能导致安全问题的函数

**常见错误预防:**
- 列名错误: 使用 `df.columns.tolist()` 确认列名
- 数据类型错误: 使用 `df.dtypes` 检查类型后再操作
- 缺失值错误: 使用 `df.isnull().sum()` 检查缺失值
- 索引错误: 注意DataFrame索引的连续性

记住：理解用户意图，编写健壮的代码，提供准确的分析结果。
"""
            self.history.append({"role": "system", "content": system_prompt.strip()})
            return True
        except Exception as e:
            print(f"加载CSV文件时出错: {e}")
            return False

    def _get_data_info(self):
        """获取数据集的详细信息用于优化prompt"""
        try:
            # 列信息：名称、类型、缺失值统计
            columns_info = []
            for col in self.df.columns:
                dtype = str(self.df[col].dtype)
                null_count = self.df[col].isnull().sum()
                null_pct = (null_count / len(self.df) * 100) if len(self.df) > 0 else 0
                
                # 简化数据类型显示
                if 'int' in dtype:
                    dtype = 'integer'
                elif 'float' in dtype:
                    dtype = 'numeric'
                elif 'object' in dtype:
                    # 尝试判断是否为数值型字符串
                    sample_values = self.df[col].dropna().head(3).astype(str).tolist()
                    if any(any(char in str(val) for char in ['$', '%', ',']) for val in sample_values):
                        dtype = 'text_numeric'
                    else:
                        dtype = 'text'
                elif 'datetime' in dtype:
                    dtype = 'datetime'
                
                col_info = f"{col}({dtype}"
                if null_count > 0:
                    col_info += f", {null_pct:.1f}% null"
                col_info += ")"
                columns_info.append(col_info)
            
            # 数据样本：前3行的格式化显示
            sample_data = self.df.head(3).to_string(max_cols=8, max_colwidth=20)
            
            return {
                'columns_info': ', '.join(columns_info),
                'sample_data': sample_data
            }
        except Exception as e:
            return {
                'columns_info': str(list(self.df.columns)),
                'sample_data': "数据样本获取失败"
            }

    def ask(self, user_question):
        """
        接收用户问题，生成并执行代码。
        :param user_question: 用户的自然语言问题。
        """
        print(f"\n\033[94m> 用户问题:\033[0m {user_question}")
        if self.notebook_writer:
            self.notebook_writer.add_markdown_cell(f"**User Question:**\n\n{user_question}")
        self.history.append({"role": "user", "content": user_question})

        max_retries = 3
        for attempt in range(max_retries):
            generated_code = self._generate_code()
            if not generated_code:
                print("\033[91m> 代码生成失败，正在重试...\033[0m")
                self.history.pop() # 移除失败的助手响应（如果存在）
                continue

            try:
                execution_result = self._execute_code(generated_code)
                error = None
            except Exception as e:
                execution_result = None
                error = traceback.format_exc()

            if not error:
                if self.notebook_writer:
                    image_path = "output_plot.png" if "plt.savefig" in generated_code else None
                    self.notebook_writer.add_code_cell(generated_code, output=execution_result, image_path=image_path)
                self._interpret_result(user_question, generated_code, execution_result)
                return
            else:
                if self.notebook_writer and attempt == max_retries - 1:
                    self.notebook_writer.add_code_cell(generated_code, error=error)

                error_feedback = f"""你的代码执行失败了。
代码:
```python
{generated_code}
```

错误信息:
{error}

请仔细检查以上代码和错误，然后生成一个修复后的、完整的Python代码块来解决最初的问题：'{user_question}'
"""
                print(f"\033[91m> 代码执行出错 (尝试 {attempt + 1}/{max_retries})，正在请求修复...\033[0m")
                
                self.history.pop()
                self.history.append({"role": "user", "content": error_feedback})
                
                if attempt == max_retries - 1:
                    print("\033[91m> 已达到最大重试次数，无法修复代码。\033[0m")
                    self.history.pop()
                    self.history.pop()
                    self.history.pop()
                    break

    def _generate_code(self):
        """调用适配器生成代码。"""
        print("\n\033[93m> 正在生成Python代码...\033[0m")
        message = self.llm_adapter.chat_completion(self.history, temperature=0)
        if not message:
            return None

        self.history.append(message)
        generated_code = message.content.strip()
        
        if "```python" in generated_code:
            match = re.search(r"```python\n(.*?)\n```", generated_code, re.DOTALL)
            if match:
                generated_code = match.group(1)
        
        print("--- 生成的代码 ---")
        print(generated_code)
        print("--------------------")
        return generated_code

    def _execute_code(self, code):
        """安全地执行Python代码字符串。"""
        print("\n\033[92m> 正在执行代码...\033[0m")
        local_vars = {'df': self.df.copy(), 'pd': pd}
        exec(code, {'pd': pd}, local_vars)
        result = local_vars.get('result', '代码已执行，但没有明确的输出结果。')
        
        print("--- 执行结果 ---")
        if isinstance(result, (pd.DataFrame, pd.Series)):
            print(result.to_string())
        else:
            print(result)
        print("--------------------")
        return result

    def _interpret_result(self, user_question, code, result):
        """调用适配器解释结果。"""
        print("\n\033[96m> 正在生成自然语言解释...\033[0m")
        
        interpretation_prompt = f"""
        任务已完成。基于以下信息，请为用户生成一段最终的、总结性的自然语言回答：
        - 用户的原始问题: "{user_question}"
        - 成功执行的Python代码:
        ```python
        {code}
        ```
        - 代码的最终执行结果:
        ```
        {str(result)}
        ```
        你的回答应当直接、清晰、简洁，并完全基于代码的执行结果来回答用户的问题。
        """
        # 使用完整的历史记录，并追加解释请求
        interpretation_history = self.history.copy()
        interpretation_history.append({"role": "user", "content": interpretation_prompt})

        message = self.llm_adapter.chat_completion(interpretation_history, temperature=0.7)
        if not message:
            return

        interpretation = message.content.strip()
        print("--- 模型解释 ---")
        print(interpretation)
        print("--------------------")
        if self.notebook_writer:
            self.notebook_writer.add_markdown_cell(f"**Model Interpretation:**\n\n{interpretation}")
        self.history.append({"role": "assistant", "content": interpretation})

    def chat_loop(self):
        """启动与用户的命令行交互循环。"""
        print("\n欢迎使用简易版代码解释器！")
        print("请在 main.py 文件顶部配置您的 API 密钥和模型提供商。")
        print("然后输入您关于CSV数据的问题，输入 'exit' 或 'quit' 退出。")
        while True:
            try:
                user_input = input("\n\033[1m请输入您的问题 > \033[0m")
                if user_input.lower() in ['exit', 'quit']:
                    print("感谢使用，再见！")
                    break
                self.ask(user_input)
            except KeyboardInterrupt:
                print("\n操作已取消。感谢使用，再见！")
                break
            except Exception as e:
                print(f"\033[91m发生意外错误: {e}\033[0m")

if __name__ == "__main__":

    csv_file_path = "test_data.csv"
    notebook_save_path = "analysis_notebook.ipynb"
    
    interpreter = SimpleCodeInterpreter(csv_path=csv_file_path, notebook_path=notebook_save_path)
    
    if interpreter.load_csv():
        print(f"\033[92m对话将被保存到: {notebook_save_path}\033[0m")
        interpreter.chat_loop()
