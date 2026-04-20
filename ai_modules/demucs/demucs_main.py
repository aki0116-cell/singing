import os
from pathlib import Path
from demusc_tool.demusc_class import DemucsSeparator
from demusc_tool.BasicPitchWorker import BasicPitchWorker

if __name__ == "__main__":
    worker = BasicPitchWorker()
    
    # 請確認這個 vocals.mp3 的路徑真的存在
    input_path = r"batch_separated\htdemucs\ヨルシカ - 忘れてください（OFFICIAL VIDEO）-Trimmed by FlexClip\vocals.mp3"
    output_path = "yorushika_pitch2.mid"
    
    if os.path.exists(input_path):
        worker.transcribe(input_path, output_path)
    else:
        print(f"❌ 找不到音檔，請檢查路徑: {input_path}")