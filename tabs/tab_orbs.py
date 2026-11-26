import customtkinter as ctk
from tkinter import messagebox


class OrbsTab(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.all_orbs_cache: list[dict] = []
        self.edited_values: dict[int, int] = {}
        self.visible_entries: dict[int, ctk.CTkEntry] = {}
        self._build()

    def _build(self):
        # 頂部批量操作與篩選列
        top_box = ctk.CTkFrame(self)
        top_box.pack(fill="x", padx=12, pady=(10, 6))

        title_row = ctk.CTkFrame(top_box, fg_color="transparent")
        title_row.pack(fill="x", padx=14, pady=(10, 4))
        ctk.CTkLabel(title_row, text="本能玉倉庫管理 (Talent Orbs)", font=ctk.CTkFont(size=15, weight="bold")).pack(
            side="left"
        )

        ctk.CTkButton(
            title_row,
            text="全部清單一鍵設為 99 顆",
            width=165,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=lambda: self._batch_set(99),
        ).pack(side="right", padx=(6, 0))

        ctk.CTkButton(
            title_row,
            text="全部清零 (0)",
            width=105,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=lambda: self._batch_set(0),
        ).pack(side="right")

        filter_row = ctk.CTkFrame(top_box, fg_color="transparent")
        filter_row.pack(fill="x", padx=14, pady=(4, 10))
        ctk.CTkLabel(filter_row, text="搜尋篩選:").pack(side="left")
        self.search_entry = ctk.CTkEntry(filter_row, placeholder_text="輸入屬性、等級(如 S) 或編號...")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=8)
        self.search_entry.bind("<KeyRelease>", lambda _e: self._render_list())

        self.only_owned_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            filter_row,
            text="僅顯示已持有 (數量大於 0)",
            variable=self.only_owned_var,
            command=self._render_list,
        ).pack(side="right")

        # 中間可捲動列表
        self.scroll_list = ctk.CTkScrollableFrame(self)
        self.scroll_list.pack(fill="both", expand=True, padx=12, pady=6)

        # 底部套用按鈕
        ctk.CTkButton(
            self,
            text="套用本能玉修改",
            height=38,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._save_orbs,
        ).pack(fill="x", padx=12, pady=(6, 12))

    def refresh_from_save(self):
        try:
            self.all_orbs_cache = self.app.manager.get_talent_orbs() or []
            self.edited_values = {item["id"]: item["value"] for item in self.all_orbs_cache}
            self._render_list()
        except Exception as e:
            for w in self.scroll_list.winfo_children():
                w.destroy()
            ctk.CTkLabel(self.scroll_list, text=f"讀取本能玉失敗：{e}", text_color="#EF4444").pack(pady=20)

    def _sync_visible_entries_to_cache(self):
        for oid, ent in self.visible_entries.items():
            raw = ent.get().strip()
            if raw.isdigit():
                self.edited_values[oid] = int(raw)

    def _render_list(self):
        self._sync_visible_entries_to_cache()
        for w in self.scroll_list.winfo_children():
            w.destroy()
        self.visible_entries.clear()

        kw = self.search_entry.get().strip().lower()
        only_owned = self.only_owned_var.get()

        matched = []
        for item in (self.all_orbs_cache or []):
            oid = item["id"]
            cur_val = self.edited_values.get(oid, item["value"])
            if only_owned and cur_val <= 0:
                continue
            if kw and kw not in str(oid) and kw not in item["name"].lower():
                continue
            matched.append((item, cur_val))

        if not matched:
            ctk.CTkLabel(self.scroll_list, text="沒有符合條件的本能玉項目", text_color="gray").pack(pady=20)
            return

        for item, cur_val in matched:
            oid = item["id"]
            row = ctk.CTkFrame(self.scroll_list, fg_color="transparent")
            row.pack(fill="x", padx=6, pady=3)

            ctk.CTkLabel(row, text=f"[{oid:03d}] {item['name']}", anchor="w").pack(side="left", fill="x", expand=True)

            ent = ctk.CTkEntry(row, width=75)
            ent.insert(0, str(cur_val))
            ent.pack(side="right", padx=(6, 0))
            self.visible_entries[oid] = ent

    def _batch_set(self, target_val: int):
        if not self.all_orbs_cache:
            messagebox.showwarning("尚未載入", "請先載入存檔。")
            return
        for item in self.all_orbs_cache:
            self.edited_values[item["id"]] = target_val
        self._render_list()

    def _save_orbs(self):
        try:
            self._sync_visible_entries_to_cache()
            self.app.manager.update_talent_orbs(self.edited_values)
            messagebox.showinfo("完成", "已更新本能玉持有數量！")
        except Exception as e:
            messagebox.showerror("套用失敗", str(e))