import pretty_midi
import numpy as np
import matplotlib.pyplot as plt
import librosa
import librosa.display

def get_pitch_sequence(midi_path, fs=50):
    midi = pretty_midi.PrettyMIDI(midi_path)
    piano_roll = midi.get_piano_roll(fs=fs)
    pitch_seq = np.argmax(piano_roll, axis=0)
    # 將沒聲音的部分設為 0
    pitch_seq = pitch_seq.astype(float)
    pitch_seq[piano_roll.sum(axis=0) == 0] = 0
    return pitch_seq

def plot_dtw_pitch_comparison(ref_midi_path, user_midi_path):
    print("🎙️ 正在進行 DTW 序列對齊與繪圖...")
    
    # 1. 提取序列
    fs = 50
    ref_pitches = get_pitch_sequence(ref_midi_path, fs=fs)
    user_pitches = get_pitch_sequence(user_midi_path, fs=fs)

    # 2. 執行 DTW 運算
    # D: 累計成本矩陣 (Cumulative cost matrix)
    # wp: 最優對齊路徑 (Warping path)
    D, wp = librosa.sequence.dtw(ref_pitches, user_pitches, subseq=True)

    # 3. 計算對齊後的分數
    # 這裡的距離越小代表越準，我們將其映射回百分比
    avg_dist = D[-1, -1] / len(wp)
    dtw_score = max(0, 100 - (avg_dist * 5)) # 係數 5 可根據測試調整

    # 4. 開始繪圖
    fig = plt.figure(figsize=(15, 10))

    # 第一張子圖：DTW 成本矩陣與最佳路徑
    ax1 = fig.add_subplot(2, 1, 1)
    librosa.display.specshow(D, x_axis='frames', y_axis='frames', ax=ax1)
    ax1.plot(wp[:, 1], wp[:, 0], label='Optimal Alignment Path', color='white', linewidth=2)
    ax1.set_title(f"DTW Alignment Logic (The 'Bridge' between Time and Pitch)")
    ax1.legend()

    # 第二張子圖：對齊後的音高比較
    ax2 = fig.add_subplot(2, 1, 2)
    # 根據 wp 路徑重新排列序列，實現「時間對齊」
    aligned_ref = ref_pitches[wp[:, 0]]
    aligned_user = user_pitches[wp[:, 1]]
    
    # 處理繪圖顯示（將 0 轉回 NaN 讓圖表斷開）
    aligned_ref[aligned_ref == 0] = np.nan
    aligned_user[aligned_user == 0] = np.nan
    
    times = np.arange(len(wp)) / fs
    ax2.plot(times, aligned_ref, color='#007bff', linewidth=3, alpha=0.6, label='Original Vocal (Standard)')
    ax2.plot(times, aligned_user, color='#dc3545', linewidth=1.5, label='Your Singing (Warped/Aligned)')
    
    ax2.set_title(f"3% Singing - Aligned Pitch (Final DTW Score: {dtw_score:.2f}%)", fontsize=14)
    ax2.set_xlabel("Warped Time Index (Normalized Steps)")
    ax2.set_ylabel("MIDI Pitch")
    ax2.grid(True, linestyle='--', alpha=0.5)
    ax2.legend(loc='upper right')

    # 設定 Y 軸範圍
    valid_pitches = aligned_ref[~np.isnan(aligned_ref)]
    if len(valid_pitches) > 0:
        ax2.set_ylim(np.min(valid_pitches) - 5, np.max(valid_pitches) + 5)

    plt.tight_layout()
    print(f"✨ 對齊完成！計算分數為: {dtw_score:.2f}%")
    plt.show()

if __name__ == "__main__":
    original_midi = "yorushika_pitch.mid"
    user_midi = "yorushika_pitch2.mid"
    
    plot_dtw_pitch_comparison(original_midi, user_midi)