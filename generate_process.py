# Looks for new folders inside user_uploads and converts them to reels
import os
import time
import subprocess
from text_to_audio import text_to_speech_file


def read_lines(path):
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return [line.strip() for line in f.readlines()]


def text_to_audio(folder):
    print("TTA - ", folder)
    with open(f"user_uploads/{folder}/desc.txt", encoding="utf-8") as f:
        text = f.read()
    print(text, folder)
    text_to_speech_file(text, folder)


def create_reel(folder):
    command = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", f"user_uploads/{folder}/input.txt",
        "-i", f"user_uploads/{folder}/audio.mp3",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black",
        "-c:v", "libx264", "-c:a", "aac", "-shortest", "-r", "30", "-pix_fmt", "yuv420p",
        f"static/reels/{folder}.mp4",
    ]
    subprocess.run(command, check=True)
    print("CR - ", folder)


if __name__ == "__main__":
    os.makedirs("user_uploads", exist_ok=True)
    os.makedirs("static/reels", exist_ok=True)

    while True:
        print("Processing queue...")
        done_folders = read_lines("done.txt")
        failed_folders = read_lines("failed.txt")

        for folder in os.listdir("user_uploads"):
            if folder in done_folders or folder in failed_folders:
                continue
            if not os.path.exists(f"user_uploads/{folder}/READY"):
                continue  # web app is still saving files
            try:
                text_to_audio(folder)
                create_reel(folder)
                with open("done.txt", "a") as f:
                    f.write(folder + "\n")
            except Exception as e:
                print("FAILED - ", folder, e)
                with open("failed.txt", "a") as f:
                    f.write(folder + "\n")
        time.sleep(4)