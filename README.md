<div align="center">

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=0,2,5,30&height=8&section=header" width="100%" />

<img src="https://raw.githubusercontent.com/WeakNewsWN/WeakNews-V3.2/main/assetswhats-new-v3-2.gif" alt="WeakNews v3.2 What's New" width="100%" />

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=0,2,5,30&height=8&section=footer" width="100%" />

<br/>

[![Version](https://img.shields.io/badge/VERSION-V3.2-0095ff?style=for-the-badge)]()
[![Platform](https://img.shields.io/badge/PLATFORM-WINDOWS-0078d7?style=for-the-badge)]()
[![VirusTotal](https://img.shields.io/badge/VIRUSTOTAL-0%20%2F%2066-16a34a?style=for-the-badge)]()

<br/>

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=800&size=34&duration=1800&pause=400&color=38BDF8&center=true&vCenter=true&repeat=true&width=760&lines=WeakNews+-+Real+Time+News;;WeakNews+-+Real+Time+News" alt="WeakNews - Real Time News" />

</div>

# WeakNews v3.2

WeakNews v3.2 is a desktop release and verification repository built to distribute the packaged application cleanly, document integrity checks clearly, and give users straightforward instructions before running the executable.

## Overview

This repository hosts release metadata, installation guidance, checksum verification details, and packaging notes for **WeakNews v3.2**. Rather than asking users to guess whether an archive is intact or why a bundled runtime triggers heuristic warnings, this page summarizes the exact release expectations in one place.

## Download & Installation

1. Open the **Releases** section of the repository and locate **v3.2**.
2. Download `WeakNews_v3.2.zip`.
3. Extract the entire archive into a dedicated folder on your computer. Do **not** run `WeakNews.exe` directly from inside the compressed ZIP view.
4. Launch `WeakNews.exe`.
5. Keep the `_internal` folder right next to `WeakNews.exe`. Do not delete, rename, or move `_internal`, as the application relies on its bundled runtime files to start.

## Integrity & SHA-256 Verification

Before running the executable, verify that the downloaded archive matches the expected SHA-256 digest:

- **Archive:** `WeakNews_v3.2.zip`
- **SHA-256:** `0b822c755c88d5322d35e5351627b8ce82814e4417833fc1b3e3c087930723b1`

If the GitHub release asset metadata or your local check reports a different digest, re-download the file from the official release and confirm which build is actually published before sharing or relying on the checksum.

## Security & Scanner Notes

- **VirusTotal Status:** 0 / 66 detections on the referenced scan.
- **Packaging Context:** Builds that bundle `cffi`, `pywebview`, and PyInstaller runtime components inside `_internal` can occasionally trigger `Suspicious` code insights or heuristic caution flags on security scanners. Those notes should be reviewed alongside hash verification and repository provenance rather than treated as proof of compromise on their own.
- **Reporting Issues:** Check `SECURITY.txt` or `SECURITY.md` in the repository for vulnerability disclosure and contact expectations.

## Repository Hygiene & Maintenance

- Temporary build artifacts, caches, virtual environments, and local secrets are excluded via `.gitignore` so future commits stay focused on source and documentation changes.
- Future releases should keep tag names consistent (such as `v3.3`), attach binaries under **Releases** assets rather than pasting large archives into issue or description boxes, and update this file whenever checksums or runtime requirements change.

## Credits

- **Built with Gemini**
