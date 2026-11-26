# BCSFE-GUI (Beta)

> **Note / 注意**：This project is currently in **Beta (`v1.0.0-beta`)**. Please always keep a backup of your original `SAVE_DATA` before editing or uploading.  
> 本專案目前處於 **Beta 測試階段（`v1.0.0-beta`）**，修改或上傳存檔前請務必保留原始 `SAVE_DATA` 備份。

A cross-platform desktop graphical user interface (GUI) for [fieryhenry/BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) (*The Battle Cats* Save File Editor), built with **CustomTkinter**.

專為《貓咪大戰爭》存檔編輯器 [BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) 打造的跨平台桌面圖形化介面工具（支援 Windows 與 macOS）。

---

## Features / 主要功能

* **Save & Transfer / 存檔與引繼**
  * Load and save local `SAVE_DATA` files with automatic backup / 讀取與儲存本地 `SAVE_DATA` 存檔（儲存時自動建立備份）。
  * Download saves directly from official servers using Transfer & Confirmation codes (`tw` / `jp` / `en` / `kr`) / 支援輸入引繼碼與認證碼直接從官方伺服器下載存檔。
  * Upload modified saves back to servers to generate new Transfer & Confirmation codes / 上傳修改後的存檔並自動取得新的引繼碼與認證碼。
  * Fix `HGT00` time-error penalties / 一鍵修復 `HGT00` 時間異常懲罰。
* **Resources & Items / 基本資源與道具素材**
  * Edit Cat Food, XP, NP, Normal/Rare/Platinum/Legend Tickets, Leadership, and Battle Items / 修改貓罐頭、XP、NP、各類轉蛋券、領導力與戰鬥道具。
  * Edit Catfruit, Catseyes, Catamins (喵力達), and Ototo Base Materials / 修改貓薄荷、貓眼石、喵力達與加碼多多建築素材。
* **Cats & Talents / 貓咪軍團與本能**
  * Batch unlock all cats, set levels (`Base + Plus`), and evolve to True/Ultra forms / 一鍵解鎖全圖鑑、批量設定等級與進化形態（三階 / 四階）。
  * Search cats by localized name or ID and edit individual cat levels, forms, and Talents / 支援名稱與編號即時搜尋，個別調整等級、形態與本能等級。
* **Stages, Facilities & Talent Orbs / 關卡、設施與本能玉**
  * Clear Main Chapters, Stories of Legend, and unlock all Superior Treasures / 主線與傳奇關卡全破、一鍵全金寶物。
  * Upgrade Ototo Cannons and Gamatoto Expedition levels / 調整貓咪砲各部件等級與加碼多多探險隊等級。
  * Manage Talent Orbs inventory with keyword/grade filtering and batch editing / 本能玉倉庫搜尋篩選與批量數量修改。

---

## Quick Start / 快速開始

### Option 1: Download Pre-built Executables / 直接下載執行檔（免安裝 Python）
Go to the [Releases](../../releases) page and download the build for your operating system:
* **Windows**: `BCSFE-GUI.exe`
* **macOS**: `BCSFE-GUI-macOS.zip` (unzip and open `BCSFE-GUI.app`)

### Option 2: Run from Source / 從原始碼執行
    git clone https://github.com/xGFIcy/BCSFE-GUI.git
    cd BCSFE-GUI
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    pip install -r requirements.txt
    python app.py

---

## Credits & Disclaimer / 致謝與免責聲明

* Powered by [fieryhenry/BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) (`bcsfe` 3.6.0).
* Always keep a backup of your original `SAVE_DATA` before editing or uploading. This project is licensed under the **GNU GPLv3**.