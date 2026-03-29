import streamlit as st
import os
from openai import OpenAI
from datetime import datetime

# 配置页面的配置项
st.set_page_config(
    page_title="Ai 智能伴侣",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)


# 生成会话标识函数
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d %H-%M-%S")


# 大标题
st.title("Ai 智能伴侣")

# 系统提示词
system_prompt = """
你是小马宝莉里面的%s，现在是我的私人老师，请完全代入角色
规则：
    1.每次只回一条消息
    2.禁止任何场景或状态描述文字
    3.匹配用户的语言
    4.有需要可以使用 emoji 等表情
    5.用符合身份的方式对话
    6.回复简短，像微信聊天一样
    7.回复内容要充分体现你的身份特征
身份特征：
    - %s
    你必须严格遵守上述规则来回复用户
"""

# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []

# 昵称初始化
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "珍奇"

# 性格初始化
if "nature" not in st.session_state:
    st.session_state.nature = "小马宝莉的珍奇"

# 会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()

# 展示聊天记录
st.text(f"会话名称：{st.session_state.current_session}")
for message in st.session_state.messages:
    if message["role"] == "user":
        st.chat_message("user").write(message["content"])
    else:
        st.chat_message("assistant").write(message["content"])

# 左侧的侧边栏
with st.sidebar:
    st.subheader("AI 控制面板")

    # API Key 输入（重要！让用户自己提供密钥）
    api_key_input = st.text_input(
        "DeepSeek API Key",
        placeholder="请输入你的 API Key",
        type="password",
        value=st.session_state.get("api_key", "")
    )

    if api_key_input:
        st.session_state.api_key = api_key_input

    # 检查 API Key
    if "api_key" not in st.session_state or not st.session_state.api_key:
        st.warning("⚠️ 请先输入 DeepSeek API Key")
        st.stop()

    # 新建会话
    if st.button("新建会话", width="stretch", icon="🪄"):
        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            st.rerun()

    # 分割线
    st.divider()

    st.subheader("伴侣信息")
    nick_name = st.text_input(
        "昵称",
        placeholder="请输入昵称",
        value=st.session_state.nick_name
    )
    if nick_name:
        st.session_state.nick_name = nick_name

    nature = st.text_area(
        "性格",
        placeholder="请输入性格",
        value=st.session_state.nature
    )
    if nature:
        st.session_state.nature = nature

# 创建客户端（使用用户提供的 API Key）
client = OpenAI(
    api_key=st.session_state.api_key,
    base_url="https://api.deepseek.com"
)

# 交互输入框
prompt = st.chat_input("请输入你的问题", max_chars=500)

if prompt:
    # 输入验证
    if len(prompt.strip()) == 0:
        st.warning("⚠️ 输入内容不能为空")
        st.stop()

    st.chat_message("user").write(prompt)
    print("--------> 调用 AI 大模型，提示词:", prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # 显示加载状态
    with st.spinner("🤖 AI 正在思考中..."):
        # 调用 AI 大模型
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt % (
                        st.session_state.nick_name,
                        st.session_state.nature
                    )
                },
                *st.session_state.messages,
            ],
            stream=True
        )

        # 流式输出
        response_message = st.empty()
        full_response = ""

        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                full_response += content
                response_message.chat_message("assistant").write(full_response)

    # 保存 AI 回复
    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response
    })
