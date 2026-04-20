import os
import tensorflow as tf
from basic_pitch.inference import predict
# 移除這行報錯的匯入：from basic_pitch import ICKPT_22050_Path

class BasicPitchWorker:
    def __init__(self):
        # 初始化 GPU 設定
        self.setup_gpu()

    def setup_gpu(self):
        gpus = tf.config.list_physical_devices('GPU')
        if gpus:
            try:
                for gpu in gpus:
                    tf.config.experimental.set_memory_growth(gpu, True)
                print(f"✅ Basic Pitch 成功連結 GPU: {gpus[0]}")
            except RuntimeError as e:
                print(f"⚠️ GPU 設定錯誤: {e}")
        else:
            print("⚠️ 未偵測到 GPU，將使用 CPU 推論。")

    def transcribe(self, audio_path, output_midi_path):
        if not os.path.exists(audio_path):
            print(f"❌ 找不到檔案: {audio_path}")
            return
            
        print(f"🎙️ 正在處理人聲轉錄: {os.path.basename(audio_path)}")
        
        # 直接執行 predict，它會自動找到內建的 22050 權重
        # 不需要手動傳入 model_path
        model_output, midi_data, note_events = predict(audio_path)
        
        # 儲存 MIDI
        midi_data.write(output_midi_path)
        print(f"✨ 轉錄完成！MIDI 檔案已存至: {output_midi_path}")
        
        return midi_data, model_output

# --- 測試執行 ---
if __name__ == "__main__":
    worker = BasicPitchWorker()
    # 這裡放你那首 ヨルシカ 的路徑
    test_path = r"C:\Users\kniou\Documents\project_in_1141\ktv_web\bakend\ai_modules\demucs\batch_separated\hhtdemucs\vocals.mp3"
    if os.path.exists(test_path):
        worker.transcribe(test_path, "yorushika_test.mid")
