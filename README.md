**English** | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-v1.0.0--beta-orange.svg)](../../releases)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS-lightgrey.svg)](../../releases)
# BCSFE-GUI (Beta)

> **Note**: This project is currently in **Beta (`v1.0.0-beta`)**. Always keep a backup of your original `SAVE_DATA` before editing or uploading.

A cross-platform desktop graphical user interface (GUI) for [fieryhenry/BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) (*The Battle Cats* Save File Editor), built with **CustomTkinter**.

---

## Features

* **Bilingual Interface**
  * Switch between **Traditional Chinese (繁體中文)** and **English** anytime via the top-right dropdown menu, with your preference saved automatically.
* **Save & Transfer**
  * Load and save local `SAVE_DATA` files with automatic backup creation.
  * Download saves directly from official servers using Transfer & Confirmation codes (`tw` / `jp` / `en` / `kr`).
  * Upload modified saves back to servers to generate new Transfer & Confirmation codes.
  * Fix `HGT00` time-error penalties in one click.
* **Resources & Items**
  * Edit Cat Food, XP, NP, Normal/Rare/Platinum/Legend Tickets, Leadership, and Battle Items.
  * Edit Catfruit, Catseyes, Catamins, and Ototo Base Materials.
* **Cats & Talents**
  * Batch unlock all cats and set levels (`Base + Plus`).
  * Search cats by localized name or ID and edit individual cat levels, forms, and Talents.
* **Stages, Facilities & Talent Orbs**
  * Clear Main Chapters, Stories of Legend, and unlock all Superior Treasures.
  * Upgrade Ototo Cannons and Gamatoto Expedition levels.
  * Manage Talent Orbs inventory with keyword/grade filtering and batch editing.

---

## Quick Start

### Option 1: Download Pre-built Executables
Go to the [Releases](../../releases) page and download the build for your operating system:
* **Windows**: `BCSFE-GUI.exe`
* **macOS**: `BCSFE-GUI-macOS.zip` (unzip and open `BCSFE-GUI.app`)

### Option 2: Run from Source
```bash
git clone https://github.com/xGFIcy/BCSFE-GUI.git
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Credits & Disclaimer

* **Core Engine**: Powered by [fieryhenry/BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) (`bcsfe` 3.6.0). All save-file decryption, parsing, and server communication logic belong to the upstream project.
* **Disclaimer**: This tool is provided for educational and personal backup purposes only. Modifying game save files may violate the game's Terms of Service and could result in account suspension or bans. Always keep a backup of your original `SAVE_DATA` before editing or uploading. The author is not responsible for any data loss or account penalties.
* **License**: Distributed under the [GNU General Public License v3.0 (GPLv3)](LICENSE).