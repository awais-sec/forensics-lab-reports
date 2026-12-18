# Lab 1: Building a Forensic Video Triage Pipeline

Fifth entry in my digital video forensics series, and the first one that isn't lecture notes. Episodes 2 through 4 covered the concepts, sampling, quantization, interlacing, redundancy, compression. This one is the hands-on lab: a Python script that does what an examiner actually does in the first few minutes with a piece of video evidence, before any real analysis starts. Hash it, pull a visual sample, and read everything the container will tell you about itself.

## The Problem Triage Solves

Hand an examiner a video file and the instinct is to open it and start watching. That's the wrong first move. Before any frame gets looked at, two things need to happen: the file's integrity needs to be locked in with a cryptographic hash, so any later claim that the evidence was altered can be checked against that original value, and the file needs a fast, non-sequential overview, because scrubbing through a full video top to bottom is slow and still relies entirely on what the viewer happens to notice.

That's what a triage script is for: hash first, sample visually second, read the container's own metadata third. None of it is deep analysis yet. It's the groundwork that makes the deep analysis trustworthy and efficient once it starts.

## The Script

```python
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
    script_dir = os.path.dirname(os.path.abspath(__file__))
    folder_path = script_dir
    sample_file = find_video_file(folder_path)

    output_dir = os.path.join(script_dir, "triage_output")
    frames_dir = os.path.join(output_dir, "extracted_frames")
    os.makedirs(frames_dir, exist_ok=True)

    # 1. HASH EVIDENCE CALCULATION (SHA-256)
    sha256_hash = hashlib.sha256()
    with open(sample_file, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    video_hash = sha256_hash.hexdigest()

    # 2. FRAME CAPTURE VIA OPENCV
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

    # 3. METADATA EXTRACTION
    media_info = MediaInfo.parse(sample_file)
    tracks_data = [track.to_data() for track in media_info.tracks]

    metadata = {
        "file_name": os.path.basename(sample_file),
        "sha256_hash": video_hash,
        "total_frames_extracted": saved_count,
        "tracks": tracks_data,
    }
    with open(os.path.join(output_dir, "metadata.json"), "w") as jf:
        json.dump(metadata, jf, indent=4)


if __name__ == "__main__":
    run_forensic_triage()
```

Three libraries, three jobs. `hashlib` reads the file in 4 KB chunks and produces its SHA-256 digest, chosen over something like MD5 specifically because MD5 is no longer considered collision-resistant, a property that matters when a hash's whole job is proving a file hasn't changed. `cv2` (OpenCV) opens the video as a frame-by-frame stream and writes out every 10th decoded frame as a JPEG. `pymediainfo` wraps the MediaInfo library to pull structured metadata straight out of the container, codecs, resolution, frame rate, encoding dates, without decoding a single frame of video.

## Running It

![Terminal output of triage.py: hash calculation, frame extraction, and metadata parsing completing in sequence](screenshots/fig-01-triage-script-terminal-output.png)

The script found `sample_evidence.mp4` in its own folder, computed the hash, pulled 38 frames out of a 377-frame video, and wrote the full metadata dump to `metadata.json`, all without any manual intervention. That's the point of triage: a single command, a consistent, repeatable process, and an output an examiner can act on immediately.

## What the Frame Sample Shows

Sampling every 10th frame isn't an arbitrary number, it's a direct trade-off against the redundancy covered in Episode 4. Video frames are heavily temporally redundant, consecutive frames look almost identical, so reviewing every single frame of a 377-frame clip wastes time on frames that mostly repeat information the examiner already has. A 1-in-10 sample cuts the review set down to 38 images while still catching anything that actually changes scene to scene.

![Six frames spread across the sample, from frame_0000 to frame_0037, showing an overhead view of a parking area as vehicles enter and park](screenshots/fig-02-extracted-frames-contact-sheet.png)

The sample itself turned out to be an overhead shot of a parking area. Frame 0000 opens on empty pavement; by frame 0007 a white vehicle is entering the frame; frame 0021 shows two vehicles parked side by side; by frame 0037 the frame has emptied out again. That's a full, usable narrative arc recovered from 6 of the 38 extracted images, without watching a single second of actual playback. That's exactly what a frame sample is supposed to deliver: enough of the story to decide where the real analytical effort should go next.

## What the Metadata Reveals

This is where `pymediainfo` earns its place in the pipeline. Pulled straight from the MP4 container, without touching a single decoded frame:

| Property | Value | Why it matters |
|---|---|---|
| Container / format | MPEG-4, `mp42/mp41` compatible | Confirms the file is a standard, unmodified MP4 structure |
| Video codec | AVC (H.264), Baseline profile, 1 reference frame | Baseline profile is a simpler, lower-complexity encode, common on lower-end or embedded capture devices |
| GOP structure | M=1, N=60 | No B-frames (M=1), and a 60-frame group-of-pictures interval |
| Resolution | 768 x 432 | Confirms the actual captured resolution independent of anything the filename or a viewer's display might claim |
| Frame rate | 12.500 FPS (constant) | An unusually low, specific frame rate, worth noting against whatever the source device claims to shoot at |
| Chroma subsampling | 4:2:0, 8-bit | Standard consumer-grade chroma subsampling |
| Audio | AAC LC, 48 kHz, 2 channels | A full stereo audio track travels with the video, itself a separate evidentiary channel |
| Encoded date | 2018-04-19 22:46:00 UTC | The date embedded in the file by the encoder, independent of the filesystem's creation or modification timestamps |

That last row is the one that matters most forensically. A file's filesystem timestamps (created, modified, accessed) are trivially easy to alter, copying a file, extracting it from an archive, or simply moving it across drives can reset them. The encoded date embedded inside the container by the device or software that produced it is a separate, independent data point. When the two disagree, that discrepancy is itself a finding, evidence that the file has been handled, converted, or copied since it was originally created, well before any frame-level analysis even starts.

The codec details matter too. A baseline-profile H.264 encode with no B-frames and only one reference frame is a specific, recognizable encoding signature, often associated with lower-end capture or processing pipelines rather than professional broadcast equipment. That's a data point toward what kind of device or software likely produced the file, long before any deeper source-identification work.

## Why Hash First

The SHA-256 computed in step one isn't just a checksum for this write-up, it's the anchor for the entire chain of custody going forward. Every later step, frame extraction, metadata parsing, any deeper analysis, operates on a copy of the evidence, and that copy's integrity is only provable because this hash was taken before any of those steps touched the file. If the hash computed at the start of an examination ever stops matching a hash computed later, that's not a minor inconsistency, it's a signal that the evidence itself needs to be questioned before anything built on top of it can be trusted.

## Where This Series Goes From Here

Triage is step zero. With the evidence hashed, visually sampled, and its metadata on the table, the series has an actual working pipeline to build real forensic techniques on top of: source identification, tamper detection, and the codec-level and frame-level artifacts the last few episodes have been laying the conceptual groundwork for.

---

**Awais Ahmed**
[Website](https://awaisahmed.dev/) · [GitHub](https://github.com/awais-sec) · [LinkedIn](https://www.linkedin.com/in/awais-sec/)
