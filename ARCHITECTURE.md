# 项目架构与模块说明

本文档详细介绍了简易版代码解释器的内部实现、核心模块及其功能。

## 整体架构

本项目的核心是一个围绕大语言模型（LLM）构建的“生成-执行-解释”循环。其工作流程如下：

1.  **用户输入**: 用户提出一个关于CSV数据的自然语言问题。
2.  **代码生成**: 系统将用户问题、对话历史和详细的数据集信息（元数据、列信息、数据样本）打包成一个精巧的系统提示（System Prompt），发送给LLM，请求其生成用于数据分析的Python代码。
3.  **代码执行**: 生成的Python代码在一个受控的本地环境中通过 `exec()` 函数执行。该环境预装了 `pandas` 等核心数据分析库。
4.  **错误处理与自愈**: 如果代码执行失败，系统会捕获错误信息，并将其连同原始代码一起反馈给LLM，请求其进行修复。这个过程最多可以重试3次。
5.  **结果解释**: 代码成功执行后，系统会将执行结果再次发送给LLM，请求其将技术性的输出（如DataFrame或数值）转换成易于理解的自然语言回答。
6.  **（可选）Notebook记录**: 在上述流程的每个关键步骤，程序都会调用 `NotebookWriter`，将用户问题、生成的代码、执行结果（或错误）以及最终的解释，都依序记录到一个Jupyter Notebook文件中。

## 核心模块说明

项目主要由以下几个模块构成：

### 1. `main.py` - 主程序模块

这是项目的入口和控制中心，包含了 `SimpleCodeInterpreter` 类。

-   **`SimpleCodeInterpreter` 类**:
    -   `__init__(self, csv_path, notebook_path=None)`: 初始化解释器，加载CSV路径，并根据需要创建 `NotebookWriter` 实例。
    -   `load_csv(self)`: 使用 `pandas` 加载CSV文件，并调用 `_get_data_info()` 生成包含数据集详细信息的系统提示。
    -   `_get_data_info(self)`: 一个辅助方法，用于分析DataFrame的形状、列类型、空值等，为LLM提供高质量的上下文。
    -   `ask(self, user_question)`: 驱动核心交互逻辑，管理代码生成、执行和自愈的重试循环。
    -   `_generate_code(self)`: 调用LLM适配器来生成Python代码。
    -   `_execute_code(self, code)`: 安全地执行代码字符串，并返回结果。
    -   `_interpret_result(self, ...)`: 调用LLM适配器，将代码执行结果转换为自然语言。
    -   `chat_loop(self)`: 启动与用户的命令行交互循环。

### 2. `llm_adapters.py` - 大语言模型适配器

该模块负责与所有符合OpenAI API标准的LLM进行通信。

-   **`OpenAIAdapter` 类**:
    -   `__init__(self, ...)`: 初始化 `openai` 客户端，需要提供 API Key, Model Name 和 Base URL。
    -   `chat_completion(self, ...)`: 发送请求到LLM的 `chat.completions` 端点，并处理返回的响应。是与LLM通信的唯一接口。

### 3. `notebook_utils.py` - Jupyter Notebook 工具

该模块提供了将对话历史和分析结果保存为 `.ipynb` 文件的功能。

-   **`NotebookWriter` 类**:
    -   `__init__(self, notebook_path)`: 初始化时，如果文件已存在则读取，否则创建一个新的Notebook对象。
    -   `add_markdown_cell(self, text)`: 添加一个包含Markdown文本的单元格。
    -   `add_code_cell(self, code, ...)`: 添加一个代码单元格，并能够安全地处理其输出（包括文本、Pandas对象、错误信息和Base64编码的图片）。
    -   `save(self)`: 使用 `nbformat` 库将内存中的Notebook对象写入到文件。

### 4. `requirements.txt`

文件列出了项目运行所需的核心Python依赖及其精确的版本号，确保了环境的一致性和可复现性。