import tkinter as tk
from tkinter import filedialog
from detector import main

def select_and_process_video():
    root = tk.Tk()
    root.withdraw()
    video_path = filedialog.askopenfilename(
        title="",
        filetypes=[("Video Files", "*.mp4 *.avi *.mkv *.mov")]
    )
    if video_path:
        main(source=video_path, camera_id="QA-TEST-01")

if __name__ == "__main__":
    select_and_process_video()
