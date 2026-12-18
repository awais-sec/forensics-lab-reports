# Lab 2: Parsing an MP4 Container at the Box Level

Sixth entry in my digital video forensics series, and the second hands-on lab. Lab 1 ran a Python triage script against `sample_evidence.mp4` and pulled its codec, resolution, and encoding date through `pymediainfo`, a summary tool that reads the container and hands back the fields it thinks matter. This lab goes a level deeper: using `mp4dump` to parse the same file's raw box structure, byte by byte, and see everything the container actually holds, including the parts a summary tool doesn't surface at all.

## Why Go Lower Than MediaInfo

`pymediainfo` (and the MediaInfo library behind it) is a parser with an opinion. It reads an MP4's box structure and reports the fields a typical consumer of that information wants: codec, resolution, frame rate, duration, language. That's exactly the right tool for triage, which is why it came first in this series.

But an MP4 file is a tree of nested boxes (the MPEG spec calls them atoms), and MediaInfo only surfaces the ones it's built to recognize. Anything outside that list, custom metadata a vendor's software wrote into the file, non-standard boxes, padding, reserved space, simply doesn't appear in a MediaInfo summary. `mp4dump`, part of the Bento4 MP4 toolset, instead walks the entire box tree and prints every box it finds, named and sized, whether or not it knows what the box means. That's the difference between a summary and an inventory, and in this file, the inventory turned up something the summary never would have.

## Running It

The analysis ran inside a Linux VM (VirtualBox), parsing the same `sample_evidence.mp4` examined in Lab 1.

![Terminal output showing the mp4dump command starting against sample_evidence.mp4](screenshots/fig-01-mp4dump-terminal-output.png)

```
mp4dump sample_evidence.mp4
[ftyp] size=8+16
  major_brand = mp42
  minor_version = 0
  compatible_brand = mp42
  compatible_brand = mp41
[moov] size=8+9592
  [mvhd] size=12+96
    timescale = 90000
    duration = 2718720
    duration(ms) = 30208
  [trak] size=8+2696
    ...
[BE7ACFCB97A9-42E8-9C71-9994-91E3AFAC] size=24+4461
[free] size=8+5705
[mdat] size=16+2791715
```

The top-level structure alone tells a story before any box gets opened: `ftyp` identifies the file as a standard MP4 (`mp42`/`mp41` compatible), `moov` carries all the structural metadata, and then, after `moov`, three boxes mediainfo never reported: an unnamed 4-letter-code box, a `free` box, and finally `mdat`, the actual compressed audio/video payload.

![Box-level hierarchy of sample_evidence.mp4, generated from the mp4dump output: ftyp, moov with its two tracks and sample tables, and the three top-level boxes after moov, including a flagged unidentified vendor box](screenshots/fig-04-mp4-box-hierarchy.png)

*Diagram built from the mp4dump output above, not a lab screenshot, to show the full box hierarchy at a glance.*

## Inside `moov`: Two Tracks, One Structure Each

`moov` holds two `trak` boxes, one per stream, each built from the same nested pattern: `tkhd` (track header: dimensions, ID), `mdia` → `hdlr` (what kind of track this is) → `minf` → `stbl` (the sample table, where the frame-level detail lives).

**Video track (`trak` #1):** 768×432, confirmed independently of mediainfo's own report. Inside its `stbl`:

- `[stsd] → [avc1] → [avcC]` — the codec entry: AVC, Baseline profile, matching Lab 1's finding exactly, now confirmed at the box level rather than through MediaInfo's interpretation of it
- `[stss] entry_count = 7` — the sync sample table: the list of frames that are full keyframes, decodable without reference to any other frame
- `[stsz] sample_count = 377` — total frame count in the video track
- `[stco] entry_count = 38` — chunk offset table, 38 physical chunks the frame data is grouped into inside `mdat`

**Audio track (`trak` #2):** `[mdia] → [stbl] → [stsd] → [mp4a] → [esds]`, AAC LC, confirmed consistent with Lab 1.

Both tracks also carry an `[edts] → [elst]` edit list with `media_rate = 1`, a straight one-to-one playback mapping with no speed adjustment or edit applied.

## Cross-Checking Against MediaInfo

Before going box-by-box, it's worth putting the two tools side by side. MediaInfo's own summary, pulled from the same file, confirms the same codec and track details the box dump reports independently:

![MediaInfo video summary: AVC Baseline@L2.2, 1 reference frame, GOP M=1 N=60, 768x432, 16:9](screenshots/fig-02-mediainfo-video-summary.png)

![MediaInfo audio summary: AAC LC, 48 kHz, 2 channels, encoded date 2018-04-19 22:46:00 UTC](screenshots/fig-03-mediainfo-audio-summary.png)

Every field here, the Baseline profile, the GOP structure, the AAC LC audio, the 2018-04-19 encode date, matches what the raw box dump shows further down. That agreement matters: it means the box-level parse isn't contradicting Lab 1's findings, it's confirming them from a lower level and then going further, into the territory MediaInfo doesn't cover at all.

## The Keyframe Count Checks Out

Lab 1's MediaInfo pass reported the video's GOP structure as M=1, N=60: no B-frames, and a keyframe scheduled roughly every 60 frames. `mp4dump` gives a way to check that claim directly instead of taking MediaInfo's word for it.

`stsz` reports 377 total frames. `stss` reports exactly 7 sync (key) frames. 377 divided by a 60-frame GOP interval is 6.28, which rounds up to 7 keyframes, one to start the sequence and one every 60 frames after. The box-level sample table and the summary tool's reported GOP structure agree. That's a small thing, but it's the kind of cross-check that matters in forensic work: two independent reads of the same file, one a high-level summary and one a raw structural parse, landing on the same number.

## The Box MediaInfo Never Mentioned

```
[BE7ACFCB97A9-42E8-9C71-9994-91E3AFAC] size=24+4461
```

This is a `uuid` box, a type the ISOBMFF spec reserves specifically for vendor-defined, non-standard metadata, identified not by a 4-character code but by a full 128-bit UUID. MediaInfo's summary said nothing about it, because MediaInfo only reports the boxes it's built to interpret, and a vendor-specific `uuid` box isn't one of them.

At 4,461 bytes, it's not a trivial amount of data either, it's larger than most of the structural boxes in `moov`. What's actually inside it is opaque without knowing the vendor's own schema for that UUID, but its existence alone is a forensic data point: whatever software produced this file embedded private metadata that a standard summary tool will never surface, and the only way to know it's there at all is to parse the container at the box level instead of trusting a summary to tell you everything.

The two boxes it sits beside are easier to account for. `[free] size=8+5705` is reserved, unused space, likely left by whatever muxing software wrote the file, no payload, just padding. `[mdat] size=16+2791715` is the payload itself, 2,791,715 bytes of the actual encoded audio and video, dwarfing every structural box around it, exactly as expected since every frame of real content lives here.

## What This Adds to the Investigation

Lab 1 established what the file is: an AVC Baseline, 768×432, 12.5 FPS video with AAC audio, encoded on a specific date, extracted from a summary parse. This lab establishes what else is in the file that a summary parse doesn't show: a structurally sound, spec-compliant box tree with one piece of unidentified vendor metadata sitting in plain sight, 4,461 bytes that mediainfo's own report never once referenced.

That's the actual argument for box-level parsing in forensic work: a summary tool is only as complete as the list of boxes it was built to recognize. Anything outside that list doesn't go away, it just goes unreported, until something walks the full tree and prints what's actually there.

---

**Awais Ahmed**
[Website](https://awaisahmed.dev/) · [GitHub](https://github.com/awais-sec) · [LinkedIn](https://www.linkedin.com/in/awais-sec/)
