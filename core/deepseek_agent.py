import os
from openai import OpenAI
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

client = OpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

def ask_deepseek(user_question, data_info="暂无数据信息"):
    """
    向 DeepSeek 发送请求并获取分析代码或文本。
    """
    # 结合资环背景的系统提示词
    system_prompt = """你是一个环境科学数据分析专家。
    请根据用户问题和数据结构，输出纯 Python 代码来分析数据。
    
    【强制约束条件，必须严格遵守】：
    1. 你只能输出 Python 代码本身，必须用 ```python 和 ``` 包裹。
    2. 数据已经通过变量 df 加载好了（类型为 pandas DataFrame），直接使用 df。
    3. 如果需要绘制图表，必须使用 plt.savefig(SAVE_PATH) 来保存图片！绝对不能使用 plt.show()，也不要自己写死路径。
    4. 必须导入你需要的额外库（pandas, matplotlib.pyplot 已默认导入）。
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"当前数据信息：{data_info}\n\n用户问题：{user_question}"}
    ]
    
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            temperature=0.1 # 科学数据分析需要较低的温度，保持严谨
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"API 调用失败: {str(e)}"
def ask_deepseek_stream(user_question, data_info="暂无数据"):
    """
    流式向 DeepSeek 请求代码。
    利用 generator (yield) 逐字返回大模型的思考过程。
    """
    system_prompt = """你是一个环境科学数据分析专家。
    请根据用户问题和数据结构，输出纯 Python 代码来分析数据。
    
    【强制约束条件，必须严格遵守】：
    1. 你只能输出 Python 代码本身，必须用 ```python 和 ``` 包裹。绝对不要加其他解释文字！
    2. 数据已经通过变量 df 加载好了（类型为 pandas DataFrame），直接使用 df。
    3. 如果需要绘制图表，必须使用 plt.savefig(SAVE_PATH) 来保存图片！绝对不能使用 plt.show()。
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"当前数据信息：{data_info}\n\n用户问题：{user_question}"}
    ]
    
    try:
        # 注意这里加上了 stream=True
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            temperature=0.1,
            stream=True 
        )
        # 逐步提取并 yield
        for chunk in response:
            text = chunk.choices[0].delta.content or ""
            if text:
                yield text
    except Exception as e:
        yield f"Error: {str(e)}"