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

def make_timed_input(folder):
    # 1. get audio length in seconds
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1",
         f"user_uploads/{folder}/audio.mp3"],
        capture_output=True, text=True, check=True,
    )
    audio_seconds = float(result.stdout.strip())

    # 2. read the image names from input.txt
    images = []
    with open(f"user_uploads/{folder}/input.txt") as f:
        for line in f:
            if line.startswith("file "):
                images.append(line.strip()[len("file "):])  # keeps the 'quotes'

    # 3. each image gets an equal share of the audio
    per_image = round(audio_seconds / len(images), 3)

    # 4. write a new file with the timings
    with open(f"user_uploads/{folder}/input_timed.txt", "w") as f:
        for img in images:
            f.write(f"file {img}\nduration {per_image}\n")
        f.write(f"file {images[-1]}\n")  # last image must be repeated or its duration is ignored

def create_reel(folder):
    command = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", f"user_uploads/{folder}/input_timed.txt",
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
                make_timed_input(folder) 
                create_reel(folder)
                with open("done.txt", "a") as f:
                    f.write(folder + "\n")
            except Exception as e:
                print("FAILED - ", folder, e)
                with open("failed.txt", "a") as f:
                    f.write(folder + "\n")
        time.sleep(4)