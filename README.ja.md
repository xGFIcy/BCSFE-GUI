# BCSFE-GUI (Beta)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-v1.0.0--beta-orange.svg)](../../releases)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS-lightgrey.svg)](../../releases)
> **注意**：本プロジェクトは現在 **Beta版（`v1.0.0-beta`）** です。セーブデータの編集やアップロードを行う前に、必ず元の `SAVE_DATA` のバックアップを保存してください。

『にゃんこ大戦争』のセーブデータエディタ [fieryhenry/BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) をベースに、**CustomTkinter** で構築したクロスプラットフォーム対応（Windows / macOS）のデスクトップ GUI ツールです。

---

## 主な機能

* **バイリンガル UI 切り替え**
  * 画面右上のドロップダウンメニューから 繁體中文（繁体字中国語） と English（英語） の表示言語をいつでも切り替えられ、設定は自動的に保存されます。
* **セーブデータと機種変更（引き継ぎ）**
  * ローカルの `SAVE_DATA` の読み込みと保存（保存時に自動でバックアップを作成）。
  * 引き継ぎコードと認証番号を入力し、公式サーバーから直接セーブデータをダウンロード（`jp` / `tw` / `en` / `kr` 対応）。
  * 編集後のセーブデータをサーバーへアップロードし、新しい引き継ぎコードと認証番号を発行。
  * `HGT00` 時間エラーペナルティのワンクリック修復。
* **基本リソース・アイテム・素材**
  * ネコカン、XP、NP、各種チケット（にゃんこ・レア・プラチナ・レジェンド）、統率力、バトルアイテムの編集。
  * マタタビ、キャッツアイ、ネコのビタン、オトート開発隊の建築素材の編集。
* **キャラクター編成・本能**
  * 全キャラクターの一括解放およびレベル設定（基本レベル + プラス値）。
  * 名前や ID によるリアルタイム検索、個別キャラクターのレベル・形態・本能レベルの編集。
* **ステージ・施設・本能玉**
  * メイン章およびレジェンドストーリーのクリア、最高のお宝の一括解放。
  * にゃんこ砲の各パーツレベルとガマトト探検隊レベルの調整。
  * 本能玉ストレージのキーワード・ランク絞り込みおよび一括数量変更。

---

## クイックスタート

### 方法 1：ビルド済み実行ファイルをダウンロード（Python 不要）
[Releases](../../releases) ページからご使用の OS 向けのファイルをダウンロードしてください：
* **Windows**：`BCSFE-GUI.exe`
* **macOS**：`BCSFE-GUI-macOS.zip`（解凍後、`BCSFE-GUI.app` を起動）

### 方法 2：ソースコードから実行
```bash
git clone https://github.com/xGFIcy/BCSFE-GUI.git
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## クレジット・免責事項

* **コアエンジン**：本プロジェクトは [fieryhenry/BCSFE-Python](https://github.com/fieryhenry/BCSFE-Python) (`bcsfe` 3.6.0) をベースに動作しており、セーブデータの復号・解析・サーバー通信ロジックはすべて同プロジェクトに帰属します。
* **免責事項**：本ツールは学習および個人的なバックアップ目的でのみ提供されています。セーブデータの改変はゲームの利用規約に違反し、アカウント停止（BAN）につながる可能性があります。編集やアップロードを行う前に、必ず元の `SAVE_DATA` のバックアップを保存してください。本ツールの使用によって生じたデータ損失やアカウントへのペナルティについて、作者は一切の責任を負いません。
* **ライセンス**：本プロジェクトは [GNU General Public License v3.0 (GPLv3)](LICENSE) の下で公開されています。