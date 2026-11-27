# BCSFE-GUI (Beta)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-v1.0.0--beta-orange.svg)](../../releases)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS-lightgrey.svg)](../../releases)
> **注意**：本專案目前處於 **Beta 測試階段（`v1.0.0-beta`）**，修改或上傳存檔前請務必保留原始 `SAVE_DATA` 備份。

專為《貓咪大戰爭》存檔編輯器 [fieryhenry/BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) 打造的跨平台桌面圖形化介面工具（支援 Windows 與 macOS），基於 **CustomTkinter** 開發。

---

## 主要功能

* **雙語介面切換**
  * 支援透過右上角選單在 繁體中文 與 English 之間即時切換 UI 語言，並自動記憶使用偏好。
* **存檔與引繼**
  * 讀取與儲存本地 `SAVE_DATA` 存檔（儲存時自動建立備份檔）。
  * 支援輸入引繼碼與認證碼，直接從官方伺服器下載存檔（支援 `tw` / `jp` / `en` / `kr`）。
  * 將修改後的存檔上傳回伺服器，並自動取得新的引繼碼與認證碼。
  * 一鍵修復 `HGT00` 時間異常懲罰。
* **基本資源與道具素材**
  * 修改貓罐頭、XP、NP、各類轉蛋券（貓咪券 / 稀有券 / 白金券 / 傳說券）、領導力與戰鬥道具。
  * 修改貓薄荷、貓眼石、喵力達與加碼多多建築素材。
* **貓咪軍團與本能**
  * 一鍵解鎖全圖鑑與批量設定等級（基本等級 + 加值）。
  * 支援名稱與編號即時搜尋，個別調整單隻貓咪的等級、形態與本能等級。
* **關卡、設施與本能玉**
  * 主線與傳奇關卡全破、一鍵解鎖全金寶物。
  * 調整貓咪砲各部件等級與加碼多多探險隊等級。
  * 本能玉倉庫關鍵字 / 階級篩選與批量數量修改。

---

## 快速開始

### 方式一：直接下載執行檔（免安裝 Python）
前往 [Releases](../../releases) 頁面下載對應作業系統的執行檔：
* **Windows**：`BCSFE-GUI.exe`
* **macOS**：`BCSFE-GUI-macOS.zip`（解壓縮後開啟 `BCSFE-GUI.app`）

### 方式二：從原始碼執行
```bash
git clone https://github.com/xGFIcy/BCSFE-GUI.git
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## 致謝與免責聲明

* **核心引擎**：本專案底層由 [fieryhenry/BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) (`bcsfe` 3.6.0) 驅動，所有存檔加解密、解析與伺服器通訊邏輯皆歸屬於該上游開源專案。
* **免責聲明**：本工具僅供學術研究與個人存檔備份使用。修改遊戲存檔可能違反遊戲服務條款並導致帳號遭封鎖，在修改或上傳存檔前請務必自行備份原始 `SAVE_DATA`。因使用本工具所造成的任何存檔損毀或帳號處分，開發者概不負責。
* **開源授權**：本專案依據 [GNU General Public License v3.0 (GPLv3)](LICENSE) 條款發布。