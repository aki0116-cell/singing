import pretty_midi
import numpy as np

import librosa
import pretty_midi
import numpy as np

def get_clean_pitch(midi_path):
    midi = pretty_midi.PrettyMIDI(midi_path)
    # 每秒取 20 個點 (fs=20)，這對評分來說夠精細了
    # piano_roll 是一個 (128, 時間步) 的矩陣
    piano_roll = midi.get_piano_roll(fs=20)
    # 取出每一時刻最強的音高
    pitch_indices = np.argmax(piano_roll, axis=0)
    # 過濾掉沒聲音的部分（設為 0）
    pitch_indices[piano_roll.sum(axis=0) == 0] = 0
    return pitch_indices.astype(float)

user_pitch = get_clean_pitch("yorushika_pitch.mid")
ref_pitch = get_clean_pitch("yorushika_pitch2.mid")

def calculate_similarity(ref_seq, user_seq):
    
    D, wp = librosa.sequence.dtw(ref_seq, user_seq, subseq=True)
    
    # 距離越小代表越準，我們將其轉化為百分比
    # 這裡可以根據你想要的「3%」敏感度來調整係數
    avg_dist = D[-1, -1] / len(wp)
    score = max(0, 100 - avg_dist * 2) # 範例公式
    return score

similarity_score = calculate_similarity(ref_pitch, user_pitch)
print(f"相似度分數: {similarity_score:.2f}%")