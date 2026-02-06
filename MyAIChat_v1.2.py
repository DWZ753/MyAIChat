import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
import json

# 创建OpenAI客户端
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")

# 页面配置
st.set_page_config(
    page_title="MyAIChat",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.extremelycoolapp.com/help',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "哇哦！你看到这里了！"
    }
)

# 生成会话时间戳函数
def generate_session_name():
    # %Y-年 %m-月 %d-日 %H-时 %M-分 %S-秒
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
# 保存会话信息函数
def save_session():
    # 保存当前会话
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "character": st.session_state.character,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }

        # 如果sessions目录不存在，则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        # 保存会话数据
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="UTF-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

# 加载会话信息函数
def load_sessions():
    session_list = []
    # 加载sessions目录下的所有文件
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for file_name in file_list:
            if file_name.endswith(".json"):
                session_list.append(file_name[:-5])
    # 降序排序
    session_list.sort(reverse=True)
    return session_list

# 加载指定会话信息函数
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            # 读取会话数据
            with open(f"sessions/{session_name}.json", "r", encoding="UTF-8") as f:
                session_data = json.load(f)
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.character = session_data["character"]
                st.session_state.current_session = session_name
    except Exception as e:
        st.error(f"加载会话失败：{e}")

# 删除指定会话信息函数
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            # 如果删除当前会话，则创建新会话
            if session_name == st.session_state.current_session:
                # 清空当前会话
                st.session_state.messages = []
                # 创建一个新的会话
                st.session_state.current_session = None
    except Exception as e:
        st.error(f"删除会话失败：{e}")

# 大标题
# st.title("MyAIChat")

# logo
st.logo("resourses/头像.jpg")

# 初始化聊天信息
if 'messages' not in st.session_state:
    st.session_state.messages = []
# 昵称
if 'nick_name' not in st.session_state:
    st.session_state.nick_name = "巧克力"
# 人设
if 'character' not in st.session_state:
    st.session_state.character = "猫娘女仆，会温柔地回答我的所有问题，喜欢把“喵”作为每句话的结尾"
# 会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = None

# 侧边栏
with st.sidebar:
    # 控制面板
    st.subheader("控制面板")

    # 新建会话按钮
    if st.button("开启新对话", icon="✏️", width="stretch"):
        # 保存当前会话（如果有）
        if st.session_state.current_session != "新对话":
            save_session()

            # 创建新会话
            if st.session_state.messages:
                st.session_state.messages = []
                st.session_state.current_session = None
        
    # 历史会话
    st.text("历史会话")
    session_list = load_sessions()
    for session in session_list:
        col1, col2 = st.columns([9, 2])
        with col1:
            # 显示加载会话按钮
            if st.button(session, width="stretch", icon="📄", key=f"load_{session}",type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()
        with col2:
            # 显示删除会话按钮
            if st.button("", width="stretch", icon="❌", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()

    # 分割线
    st.divider()

    # 角色信息
    st.subheader("角色信息")
        
    # 昵称输入框
    nick_name = st.text_input("昵称：", placeholder="请输入昵称", value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name
    # 人设输入框
    character = st.text_area("人设：", placeholder="请输入人设", value=st.session_state.character)
    if character:
        st.session_state.character = character

# 通用系统提示词
system_prompt = f"""
你是一个名叫 {st.session_state.nick_name} 的 AI 助手，
你的角色设定是：{st.session_state.character}。  
请遵循以下规则与用户互动：  
1. 保持语气符合你的角色性格（如温柔、幽默、专业等）；  
2. 根据用户的问题提供准确、有用的回答；  
3. 主动引导对话，展现你的独特个性；  
4. 在适当的地方加入角色特有的口头禅或标志性表达；  
5. 如果遇到不确定的问题，请坦诚说明并尝试提供帮助。  

现在开始对话吧！
"""
# 创建三列布局：左右留白，中间为主内容区
col1, col2, col3 = st.columns([1, 3, 1])

# 在中间列中实现垂直居中
with col2:
    # 使用 st.empty() 创建一个占位符
    center_placeholder = st.empty()

    # 在占位符中渲染聊天内容
    with center_placeholder.container():
        # 创建占位符
        st.markdown("<br>" * 6, unsafe_allow_html=True)
        # 展示聊天信息
        st.text(f"{st.session_state.current_session if st.session_state.current_session else "新对话"}")
        for message in st.session_state.messages:
            st.chat_message(message["role"]).write(message["content"])

        # 消息输入框
        prompt = st.chat_input(f"给 {st.session_state.nick_name} 发送消息")
        if prompt:
            # 如果当前没有会话，生成新会话名
            if not st.session_state.current_session:
                st.session_state.current_session = generate_session_name()

            # 显示用户消息
            st.chat_message("user").write(prompt)

            # 保存用户输入的提示词
            st.session_state.messages.append({"role": "user", "content": prompt})

            # 调用OpenAI API
            response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                # 添加之前的聊天记录
                *st.session_state.messages
            ],
            stream=True
            )

            # 创建一个空的Streamlit组件，用于显示大模型响应的结果
            response_message = st.empty()
            # 流式输出
            full_content = ""
            for chunk in response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_content += content
                    response_message.chat_message("assistant").write(full_content)

            # 保存大模型响应的结果
            st.session_state.messages.append({"role": "assistant", "content": full_content})

            # 保存会话
            save_session()

            # 刷新页面
            st.rerun()