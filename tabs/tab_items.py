import customtkinter as ctk
from tkinter import messagebox

ITEM_LABELS = {
    "battle_items": [
        "加速 (Speed Up)",
        "寶物雷達 (Treasure Radar)",
        "土豪貓 (Rich Cat)",
        "貓型電腦 (Cat CPU)",
        "洞悉先機 (Cat Jobs)",
        "狙擊手 (Sniper the Cat)",
    ],
    "catseyes": [
        "EX 貓眼石 (Special)",
        "稀有貓眼石 (Rare)",
        "激稀有貓眼石 (Super Rare)",
        "超激稀有貓眼石 (Uber Rare)",
        "傳說貓眼石 (Legend)",
        "暗黑貓眼石 (Dark Catseye)",
    ],
    "catamins": [
        "喵力達 A (Catamin A)",
        "喵力達 B (Catamin B)",
        "喵力達 C (Catamin C)",
    ],
    "base_materials": [
        "磚塊 (Bricks)",
        "羽毛 (Feathers)",
        "煤炭 (Coal)",
        "齒輪 (Sprockets)",
        "黃金 (Gold)",
        "隕石 (Meteorite)",
        "獸骨 (Beast Bones)",
        "菊石 (Ammonite)",
    ],
    "catfruit": [
        "紫色貓薄荷種子", "紅色貓薄荷種子", "藍色貓薄荷種子", "綠色貓薄荷種子", "黃色貓薄荷種子",
        "紫色貓薄荷果實", "紅色貓薄荷果實", "藍色貓薄荷果實", "綠色貓薄荷果實", "黃色貓薄荷果實",
        "彩虹貓薄荷果實",
        "古代貓薄荷種子", "古代貓薄荷果實",
        "彩虹貓薄荷種子",
        "黃金貓薄荷果實", "黃金貓薄荷種子",
        "惡魔貓薄荷種子", "惡魔貓薄荷果實",
        "紫獸石", "紅獸石", "蒼獸石", "翠獸石", "黃獸石",
        "紫獸結晶", "紅獸結晶", "蒼獸結晶", "翠獸結晶", "黃獸結晶",
        "虹獸石", "虹獸結晶",
    ],
}

CATEGORY_NAMES = {
    "battle_items": "戰鬥道具",
    "catfruit": "貓薄荷與獸石",
    "catseyes": "貓眼石",
    "catamins": "喵力達",
    "base_materials": "城開發素材",
}


class ItemsTab(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.sub_tabs = ctk.CTkTabview(self)
        self.sub_tabs.pack(fill="both", expand=True, padx=6, pady=4)

        self.entries_by_cat: dict[str, list[ctk.CTkEntry]] = {}
        self.scroll_frames: dict[str, ctk.CTkScrollableFrame] = {}

        for cat_key, tab_title in CATEGORY_NAMES.items():
            tab = self.sub_tabs.add(tab_title)
            self._build_category_page(tab, cat_key, tab_title)

    def _build_category_page(self, parent, cat_key: str, tab_title: str):
        bulk_bar = ctk.CTkFrame(parent)
        bulk_bar.pack(fill="x", padx=8, pady=(6, 4))

        ctk.CTkLabel(bulk_bar, text="本頁全部設為:").pack(side="left", padx=(10, 6), pady=6)
        bulk_entry = ctk.CTkEntry(bulk_bar, width=90)
        bulk_entry.insert(0, "999")
        bulk_entry.pack(side="left", padx=4, pady=6)

        ctk.CTkButton(
            bulk_bar,
            text="一鍵填入並套用",
            width=120,
            command=lambda k=cat_key, be=bulk_entry: self._apply_bulk(k, be),
        ).pack(side="left", padx=8, pady=6)

        ctk.CTkButton(
            bulk_bar,
            text="儲存本頁修改",
            width=110,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=lambda k=cat_key, t=tab_title: self._save_category(k, t),
        ).pack(side="right", padx=10, pady=6)

        scroll = ctk.CTkScrollableFrame(parent)
        scroll.pack(fill="both", expand=True, padx=8, pady=4)
        self.scroll_frames[cat_key] = scroll
        self.entries_by_cat[cat_key] = []

        ctk.CTkLabel(scroll, text="請先載入存檔以顯示所有細項", text_color="gray").pack(pady=30)

    def refresh_from_save(self):
        all_items = self.app.manager.get_detailed_items()

        for cat_key, values in all_items.items():
            scroll = self.scroll_frames[cat_key]
            for widget in scroll.winfo_children():
                widget.destroy()

            entries: list[ctk.CTkEntry] = []
            labels = ITEM_LABELS.get(cat_key, [])

            for idx, val in enumerate(values):
                item_name = labels[idx] if idx < len(labels) else f"項目 #{idx}"
                row_label = ctk.CTkLabel(scroll, text=f"[{idx:02d}] {item_name}")
                row_label.grid(row=idx, column=0, padx=12, pady=5, sticky="w")

                entry = ctk.CTkEntry(scroll, width=140)
                entry.insert(0, str(val))
                entry.grid(row=idx, column=1, padx=12, pady=5, sticky="e")
                entries.append(entry)

            scroll.grid_columnconfigure(1, weight=1)
            self.entries_by_cat[cat_key] = entries

    def _apply_bulk(self, cat_key: str, bulk_entry: ctk.CTkEntry):
        entries = self.entries_by_cat.get(cat_key, [])
        if not entries:
            messagebox.showwarning("尚未載入", "請先載入存檔。")
            return
        try:
            val = int(bulk_entry.get().strip())
            for e in entries:
                e.delete(0, "end")
                e.insert(0, str(val))
            self._save_category(cat_key, CATEGORY_NAMES[cat_key])
        except ValueError:
            messagebox.showerror("格式錯誤", "請輸入整數數字。")

    def _save_category(self, cat_key: str, tab_title: str):
        entries = self.entries_by_cat.get(cat_key, [])
        if not entries:
            messagebox.showwarning("尚未載入", "請先載入存檔。")
            return
        try:
            values = [int(e.get().strip() or 0) for e in entries]
            self.app.manager.update_detailed_items(cat_key, values)
            self.app.set_status(f"已更新「{tab_title}」所有細項數量")
            messagebox.showinfo("已套用", f"「{tab_title}」的修改已寫入記憶體！")
        except ValueError:
            messagebox.showerror("格式錯誤", "所有項目都必須輸入整數數字。")
        except Exception as e:
            messagebox.showerror("儲存失敗", str(e))