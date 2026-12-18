# Digital Forensics Portfolio

A series of hands-on digital forensics examinations covering disk acquisition, Windows
Registry analysis, credential recovery, file system internals, live memory forensics,
steganography, mobile device forensics, and digital video forensics.

**Author:** Awais Ahmed
**Program:** B.S. Digital Forensics and Cyber Security (DFCS)
**Certification Track:** Certified Computer Forensics Analyst (CCFA)

## Reports

| # | Report | Focus |
|---|--------|-------|
| 1 | [Forensic Acquisition of a USB Storage Device](01-ftk-imager-usb-acquisition/README.md) | Bit-by-bit E01 imaging and hash verification with FTK Imager |
| 2 | [Windows Registry Artifact Analysis](02-windows-registry-forensics/README.md) | Full case investigation across 36 findings, cross-validated with Autopsy and RegRipper |
| 3 | [SAM Hash Extraction and Password Recovery](03-sam-hash-extraction/README.md) | Offline credential auditing with PwDump7, ophcrack, and Hash Suite |
| 4 | [NTFS File System and Master File Table Analysis](04-ntfs-mft-analysis/README.md) | MFT internals, resident vs. non-resident files, and deleted file recovery |
| 5 | [Live Memory Forensics with Volatility 3](05-volatility-memory-forensics/README.md) | RAM acquisition and plugin-based triage, including malware false-positive analysis |
| 6 | [GIF Steganography: Embedding and Extraction](06-gif-steganography/README.md) | LSB steganography and integrity verification |
| 7 | [Mobile Device Forensics via ADB](07-mobile-adb-forensics/README.md) | Live Android 13 acquisition and the limits of non-root access |
| 8 | [Digital Video Forensics: Why We Can't Just Trust Our Eyes Anymore](08-digital-video-forensics-intro/README.md) | The case history and legal background behind source identification and tamper detection in digital video |
| 9 | [Digital Videos: Basic Concepts](09-digital-video-basic-concepts/README.md) | Pixels, spatial/temporal sampling, resolution standards, and frame rate fundamentals |
| 10 | [Digital Video Quality, Sampling, and Camera Categories](10-video-quality-sampling-camera-categories/README.md) | Quantization, bit depth, interlacing artifacts, and the camera categories an examiner encounters in casework |
| 11 | [Video Compression: Redundancy, Frame Prediction, and the Transform Domain](11-video-compression-redundancy/README.md) | Spatial/temporal redundancy, the human visual system, and the mechanisms behind lossy/lossless compression |
| 12 | [Lab 1: Building a Forensic Video Triage Pipeline](12-forensic-video-triage-pipeline/README.md) | A Python triage script: SHA-256 hashing, frame sampling, and container metadata extraction |
| 13 | [Lab 2: Parsing an MP4 Container at the Box Level](13-mp4-container-box-parsing/README.md) | Box-level MP4 inspection with mp4dump, cross-checked against MediaInfo's summary |

Reports 2, 3, and 4 form a connected case (the Mantooth case); findings in each
reference and build on the others. Reports 8 through 13 form the Digital Video
Forensics sub-series, moving from legal/historical background through core
concepts into hands-on triage and container-level analysis.

## Practical Field Reference

A consolidated reference of tools, commands, file/registry paths, and operational notes
synthesized across all of the above: [DFCS Practical Field Reference](field-reference.md).
