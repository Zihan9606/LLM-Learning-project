from openrouter import OpenRouter  # 从 openrouter 包中导入 OpenRouter 客户端类
import os  # 导入 os 模块，用于读取环境变量和执行系统命令

# 使用 OpenRouter 客户端，API key 从环境变量 OPENROUTER_API_KEY 读取
with OpenRouter(api_key=os.getenv("OPENROUTER_API_KEY")) as client:
    # 读取本地 Agent.md 文件，作为系统提示的一部分
    agentmd = open("Agent.md", "r").read()
    # 读取本地 SKILL.md 文件，作为系统提示的一部分
    skillmd = open("SKILL.md", "r").read()
    # 初始化对话消息，系统角色内容为 Agent.md + SKILL.md 文本
    messages = [{"role": "system", "content": agentmd + skillmd}]

    # 外层循环：不断读取用户输入并与模型互动
    while True:
        user_input = input("\n【你】 ")  # 在命令行提示用户输入
        # 将用户输入追加到消息列表，role:user 表示这是用户提问
        messages.append({"role": "user", "content": user_input})

        # 内层循环：处理模型回复及命令执行，直到模型返回完成信号
        while True:
            # 调用 OpenRouter 的 chat.send 接口，使用模型 openai/gpt-5.4
            response = client.chat.send(model="openai/gpt-5.4", messages=messages)
            # 提取模型返回的文本内容
            reply = response.choices[0].message.content
            # 将助手回复追加到消息列表，继续保持对话上下文
            messages.append({"role": "assistant", "content": reply})
            # 输出助手回答，绿色显示
            print(f"\033[32m【AI】 {reply}\n\033[0m")

            # 如果回复以“完成:”开头，结束内层循环，回到用户输入
            if reply.strip().startswith("完成:"):
                break

            # 否则，从助手回复里解析“命令:”后面的 shell 命令并执行
            command_result = os.popen(reply.strip().split("命令:")[1].strip()).read()
            # 打印命令执行结果
            print(f"【Agent】执行完毕{command_result}\n")
            # 将执行结果反馈给模型，作为新的用户消息继续对话
            messages.append({"role": "user", "content": f"执行完毕 {command_result}"})