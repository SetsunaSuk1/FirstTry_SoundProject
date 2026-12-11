import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
from scipy.io import wavfile
from scipy.signal import find_peaks
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


def load_audio(file_path):
    fs, data = wavfile.read(file_path)
    if len(data.shape) > 1:
        data = data[:, 0]
    if data.dtype != 'float32':
        data = data.astype('float32') / 32768.0
    return fs, data


def apply_bandpass_filter(data, fs, lowcut, highcut, order=4):
    nyq = 0.5 * fs
    low = lowcut / nyq
    high = highcut / nyq
    b, a = signal.butter(order, [low, high], btype='band')
    return signal.filtfilt(b, a, data)


def auto_detect_clicks(data, fs, prominence_threshold=0.0001):
    """自动检测信号中的 click 波峰"""
    energy = data ** 2
    peaks, _ = find_peaks(energy, prominence=prominence_threshold)
    times = peaks / fs
    return times


def plot_comparison(data, filtered_data, fs, lowcut, highcut, detect_times=None):
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    time = np.arange(len(data)) / fs

    # 原始数据
    axes[0, 0].plot(time, data, color='blue', linewidth=0.5)
    axes[0, 0].set_title('原始波形')
    axes[0, 0].set_ylabel('Amplitude')

    f, t, Sxx = signal.spectrogram(data, fs, nperseg=1024, noverlap=512)
    axes[1, 0].pcolormesh(t, f, 10 * np.log10(Sxx + 1e-10), shading='gouraud', cmap='inferno')
    axes[1, 0].set_title('原始声谱图')
    axes[1, 0].set_ylabel('Frequency (Hz)')
    axes[1, 0].set_xlabel('Time (s)')
    axes[1, 0].set_ylim(0, min(21000, fs / 2))

    # 滤波后数据
    axes[0, 1].plot(time, filtered_data, color='green', linewidth=0.5)
    axes[0, 1].set_title(f'滤波后波形 ({lowcut} - {highcut} Hz)')

    f_f, t_f, Sxx_f = signal.spectrogram(filtered_data, fs, nperseg=1024, noverlap=512)
    axes[1, 1].pcolormesh(t_f, f_f, 10 * np.log10(Sxx_f + 1e-10), shading='gouraud', cmap='inferno')
    axes[1, 1].set_title('滤波后声谱图')
    axes[1, 1].set_xlabel('Time (s)')
    axes[1, 1].set_ylim(0, min(21000, fs / 2))

    # ================= 修改点：把红叉画得更显眼 =================
    if detect_times is not None and len(detect_times) > 0:
        # 在右上角的波形图上画红色的竖线（像是标尺一样）
        for t_mark in detect_times:
            axes[0, 1].axvline(x=t_mark, color='red', linestyle='--', linewidth=1.5)

        # 在右下角的声谱图上，用红色的点标出来，高度放在 18000Hz 的位置（绝对显眼）
        y_marks = [18000] * len(detect_times)
        axes[1, 1].scatter(detect_times, y_marks, color='red', marker='v', s=80, label='Detected')
        axes[1, 1].legend(loc='upper right')
    # ====================================================

    plt.tight_layout()
    return fig


if __name__ == "__main__":
    file_path = os.path.join('data', 'sample_AtlanticSpottedDolphin_1961_6102500A.wav')
    fs, data = load_audio(file_path)

    # 1. 滤波
    filtered_data = apply_bandpass_filter(data, fs, 4000, 15000)

    # 2. 检测
    detect_times = auto_detect_clicks(filtered_data, fs, prominence_threshold=0.0008)
    print(f"检测完成！共检测到 {len(detect_times)} 个 click。")

    # 3. 画图
    fig = plot_comparison(data, filtered_data, fs, 4000, 15000, detect_times=detect_times)
    plt.show()