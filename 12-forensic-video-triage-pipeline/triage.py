import cv2
import hashlib
import json
import os
from pymediainfo import MediaInfo

def find_video_file(folder_path):
    """Return the first video file found in folder_path."""
    video_exts = (".mp4", ".avi", ".mov", ".mkv", ".wmv", ".flv", ".m4v", ".mpg", ".mpeg")
    for fname in os.listdir(folder_path):
        if fname.lower().endswith(video_exts):
            return os.path.join(folder_path, fname)
    return None


def run_forensic_triage():
    # Auto-detect the folder this script lives in
    script_dir = os.path.dirname(os.path.abspath(__file__))
    folder_path = script_dir

    print(f"[*] Scanning folder: {folder_path}")
    sample_file = find_video_file(folder_path)

    if not sample_file:
        print(f"[!] ERROR: No video file (.mp4/.avi/.mov/.mkv) found in '{folder_path}'")
        return

    print(f"[+] Video File Found: {os.path.basename(sample_file)}")

    output_dir = os.path.join(script_dir, "triage_output")
    frames_dir = os.path.join(output_dir, "extracted_frames")
    os.makedirs(frames_dir, exist_ok=True)

    # 1. HASH EVIDENCE CALCULATION (SHA-256)
    print("[*] Calculating SHA-256 Hash...")
    sha256_hash = hashlib.sha256()
    with open(sample_file, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    video_hash = sha256_hash.hexdigest()
    print(f"[+] SHA-256 Hash: {video_hash}")

    # 2. FRAME CAPTURE VIA OPENCV
    print("[*] Extracting frames...")
    cap = cv2.VideoCapture(sample_file)
    frame_count = 0
    saved_count = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if frame_count % 10 == 0:
            frame_path = os.path.join(frames_dir, f"frame_{saved_count:04d}.jpg")
            cv2.imwrite(frame_path, frame)
            saved_count += 1
        frame_count += 1
    cap.release()
    print(f"[+] Extracted {saved_count} frames into '{frames_dir}'")

    # 3. METADATA EXTRACTION
    print("[*] Parsing metadata...")
    tracks_data = []
    try:
        media_info = MediaInfo.parse(sample_file)
        tracks_data = [track.to_data() for track in media_info.tracks]
    except Exception as e:
        print(f"[!] MediaInfo Note: {e}")

    metadata = {
        "file_name": os.path.basename(sample_file),
        "file_path": sample_file,
        "sha256_hash": video_hash,
        "total_frames_extracted": saved_count,
        "tracks": tracks_data
    }

    json_path = os.path.join(output_dir, "metadata.json")
    with open(json_path, "w") as jf:
        json.dump(metadata, jf, indent=4)

    print("\n--- TRIAGE COMPLETED SUCCESSFULLY ---")
    print(f"1. Hash Evidence : {video_hash}")
    print(f"2. Saved Frames  : {saved_count} images")
    print(f"3. Metadata File : {json_path}")


if __name__ == "__main__":
    run_forensic_triage()