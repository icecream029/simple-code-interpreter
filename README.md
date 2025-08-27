# 简易版代码解释器

这是一个命令行的本地代码解释器，专门用于通过自然语言与CSV数据进行交互。你可以用自然语言提问，系统会：

1.  生成Python代码来分析数据。
2.  执行代码并处理数据。
3.  如果代码出错，会自动尝试修复。
4.  用自然语言解释分析结果。
5.  (可选) 将整个对话过程（问题、代码、结果、解释）保存到Jupyter Notebook中。

## 特性

- **自然语言交互**: 用对话的方式进行数据分析。
- **统一API标准**: 使用与OpenAI兼容的API标准，可轻松接入各类模型服务。
- **代码自动修复**: 在代码执行失败时，利用LLM进行多轮自动纠错。
- **上下文感知**: 能够记住对话历史，支持追问。
- **Jupyter Notebook 导出**: 可以将完整的分析过程保存为 `.ipynb` 文件，便于记录和分享。

## 安装

1.  **克隆仓库**
    ```bash
    git clone https://github.com/icecream029/simple-code-interpreter.git
    cd simple-code-interpreter
    ```

2.  **安装依赖**
    ```bash
    pip install -r requirements.txt
    ```
    *注意: `requirements.txt` 包含了运行本程序所需的核心库，如 `pandas` 和 `openai`。*

## 配置

在运行程序之前，你需要直接在 `main.py` 文件顶部配置你的API密钥、模型名称和API端点。

1.  **打开 `main.py` 文件**

2.  **找到并修改配置变量**
    ```python
    # --- API 配置 ---
    BASE_URL = "https://api.openai.com/v1"  # 代理/兼容API端点
    OPENAI_API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" # 真实API密钥
    MODEL_NAME = "gpt-4o" # 模型名称
    ```

## 使用方法

1.  **设置文件路径**
    打开 `main.py` 文件，滚动到底部的 `if __name__ == "__main__":` 代码块。
    -   `csv_file_path`: 修改为你想要分析的CSV文件的路径。
    -   `notebook_save_path`: (可选) 设置你希望保存对话的Jupyter Notebook的路径。如果不需要保存，可以将其设置为 `None`。

    ```python
    if __name__ == "__main__":
        csv_file_path = "test_data.csv"  # <-- 修改这里
        notebook_save_path = "analysis_notebook.ipynb" # <-- 修改这里 (或设为 None)
        
        interpreter = SimpleCodeInterpreter(csv_path=csv_file_path, notebook_path=notebook_save_path)
        # ...
    ```

2.  **运行程序**
    直接在终端中运行 `main.py` 脚本。
    ```bash
    python main.py
    ```

程序启动后，会加载你在代码中指定的数据文件并显示预览。然后你就可以开始提问了。

```
成功加载CSV文件: test_data.csv
数据前5行预览:
...

对话将被保存到: analysis_session.ipynb

欢迎使用简易版代码解释器！
...
请输入您的问题 > 哪个类别的总销售额最高？
```

输入 `exit` 或 `quit` 来结束会话。