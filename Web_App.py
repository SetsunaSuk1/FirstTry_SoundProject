import streamlit as st
import matplotlib.pyplot as plt
import io
from scipy.io import wavfile
import test

st.set_page_config(layout="wide", page_title="海豚声学信号处理")
st.title("🐬 海洋哺乳动物声学信号处理工具")

# 侧边栏：现在有两个部分的参数
st.sidebar.header("1. 带通滤波器设置")
lowcut = st.sidebar.slider("低截频率 (Hz)", min_value=0, max_value=5000, value=4000, step=100)
highcut = st.sidebar.slider("高截频率 (Hz)", min_value=5000, max_value=22000, value=15000, step=500)

st.sidebar.header("2. Click 自动检测设置")
# 这个滑块用来调节检测灵敏度
prominence = st.sidebar.slider("检测阈值 (越小越敏感)", min_value=0.0001, max_value=0.0020, value=0.0008, step=0.00005, format="%.5f")
uploaded_file = st.file_uploader("请选择你的音频文件", type=["wav"])

if uploaded_file is not None:
    try:
        fs, data = wavfile.read(io.BytesIO(uploaded_file.read()))

        if len(data.shape) > 1:
            data = data[:, 0]
        if data.dtype != 'float32':
            data = data.astype('float32') / 32768.0

        st.success(f"读取成功！采样率: {fs} Hz, 时长: {len(data) / fs:.2f} 秒")

        if lowcut >= highcut:
            st.error("⚠️ 参数错误：低截频率不能大于或等于高截频率！")
        elif highcut >= fs / 2:
            st.warning(f"⚠️ 提示：高截频率不能超过奈奎斯特频率 ({fs / 2} Hz)。")
        else:
            # 1. 计算滤波
            filtered_data = test.apply_bandpass_filter(data, fs, lowcut, highcut)

            # 2. 自动检测（调用你刚才写的函数）
            detect_times = test.auto_detect_clicks(filtered_data, fs, prominence_threshold=prominence)

            # 显示检测到了多少个
            st.info(f"🎯 在当前阈值下，算法共检测到 **{len(detect_times)}** 个 click 信号。")

            # 3. 画图
            fig = test.plot_comparison(data, filtered_data, fs, lowcut, highcut, detect_times=detect_times)

            plot_placeholder = st.empty()
            plot_placeholder.pyplot(fig)
            plt.close(fig)

    except Exception as e:
        st.error(f"文件处理失败: {e}")