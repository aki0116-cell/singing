import demucs.separate
import shlex
import os


import os
import demucs.separate

class DemucsSeparator:
    def __init__(self, model_name="htdemucs", output_format="mp3"):
        self.model_name = model_name
        self.output_format = output_format

    def separate_vocals(self, track_path, output_dir="separated"):
        """
        將音檔分離為：伴奏 (no_vocals) 與 人聲 (vocals)
        """
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # 這裡加上 --two-stems vocals，後端就只會產生兩個檔案，省空間又快
        cmd = [
            "-n", self.model_name,
            f"--{self.output_format}",
            "--two-stems", "vocals",
            "-o", output_dir,
            track_path
        ]

        print(f"--- 開始處理: {os.path.basename(track_path)} ---")
        
        try:
            # 呼叫 demucs 核心
            demucs.separate.main(cmd)
            
            # 解析最終路徑 (Demucs 的預設路徑規則)
            song_name = os.path.splitext(os.path.basename(track_path))[0]
            final_folder = os.path.join(output_dir, self.model_name, song_name)
            
            return {
                "status": "success",
                "instrumental": os.path.join(final_folder, "no_vocals.mp3"),
                "vocals": os.path.join(final_folder, "vocals.mp3")
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}