import customtkinter as ctk
from tkinter import messagebox

FORM_OPTIONS = ["0 - 一階 (Normal)", "1 - 二階 (Evolved)", "2 - 三階 (True)", "3 - 四階 (Ultra)"]


class CatsTab(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.all_cats_cache: list[dict] = []
        self.talent_entries: list[tuple[ctk.CTkEntry, int]] = []
        self._build()

    def _build(self):
        # ================= 區塊 1：全圖鑑批量操作 =================
        batch_box = ctk.CTkFrame(self)
        batch_box.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(batch_box, text="全圖鑑批量操作 (所有貓咪)", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 6)
        )

        row1 = ctk.CTkFrame(batch_box, fg_color="transparent")
        row1.pack(fill="x", padx=14, pady=4)
        ctk.CTkButton(row1, text="一鍵解鎖全圖鑑貓咪", fg_color="#16A34A", hover_color="#15803D", command=self._unlock_all).pack(
            side="left", fill="x", expand=True, padx=(0, 6)
        )
        ctk.CTkButton(row1, text="全部設為三階形態", command=lambda: self._set_all_form(2)).pack(
            side="left", fill="x", expand=True, padx=6
        )
        ctk.CTkButton(row1, text="全部設為四階形態", command=lambda: self._set_all_form(3)).pack(
            side="left", fill="x", expand=True, padx=(6, 0)
        )

        row2 = ctk.CTkFrame(batch_box, fg_color="transparent")
        row2.pack(fill="x", padx=14, pady=(6, 12))
        ctk.CTkLabel(row2, text="全體基礎 Lv:").pack(side="left")
        self.all_base = ctk.CTkEntry(row2, width=70)
        self.all_base.insert(0, "50")
        self.all_base.pack(side="left", padx=(6, 12))

        ctk.CTkLabel(row2, text="全體 +值 Lv:").pack(side="left")
        self.all_plus = ctk.CTkEntry(row2, width=70)
        self.all_plus.insert(0, "90")
        self.all_plus.pack(side="left", padx=(6, 12))

        ctk.CTkButton(row2, text="套用全體等級", command=self._apply_all_level).pack(side="right")

        # ================= 區塊 2：名稱搜尋與單隻貓咪詳細編輯 =================
        single_box = ctk.CTkFrame(self)
        single_box.pack(fill="both", expand=True, padx=12, pady=8)
        ctk.CTkLabel(
            single_box,
            text="單隻貓咪查詢與參數編輯 (支援名稱 / ID 搜尋)",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).pack(anchor="w", padx=14, pady=(10, 6))

        split = ctk.CTkFrame(single_box, fg_color="transparent")
        split.pack(fill="both", expand=True, padx=14, pady=(2, 12))

        # 左欄：搜尋框 + 貓咪結果列表
        left_panel = ctk.CTkFrame(split, width=280)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)

        search_row = ctk.CTkFrame(left_panel, fg_color="transparent")
        search_row.pack(fill="x", padx=8, pady=8)
        self.search_entry = ctk.CTkEntry(search_row, placeholder_text="輸入貓名或 ID (例: 姆特 / 0)")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.search_entry.bind("<KeyRelease>", lambda _e: self._filter_cat_list())
        ctk.CTkButton(search_row, text="重整", width=50, command=self.refresh_cat_catalog).pack(side="right")

        self.cat_list_frame = ctk.CTkScrollableFrame(left_panel, height=320)
        self.cat_list_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # 右欄：選中貓咪的詳細屬性與本能編輯
        right_panel = ctk.CTkFrame(split)
        right_panel.pack(side="right", fill="both", expand=True)

        id_row = ctk.CTkFrame(right_panel, fg_color="transparent")
        id_row.pack(fill="x", padx=12, pady=(10, 4))
        ctk.CTkLabel(id_row, text="貓咪編號 (ID):").pack(side="left")
        self.cat_id_entry = ctk.CTkEntry(id_row, width=70)
        self.cat_id_entry.insert(0, "0")
        self.cat_id_entry.pack(side="left", padx=6)
        ctk.CTkButton(id_row, text="讀取此編號", width=95, command=self._load_single).pack(side="left")

        self.cat_name_label = ctk.CTkLabel(
            right_panel,
            text="目前選中：尚未讀取（請點選左側清單或輸入 ID）",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#38BDF8",
            wraplength=360,
            justify="left",
        )
        self.cat_name_label.pack(anchor="w", padx=12, pady=(4, 8))

        self.single_unlocked_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(right_panel, text="已解鎖此貓咪 (Unlocked)", variable=self.single_unlocked_var).pack(
            anchor="w", padx=12, pady=4
        )

        lv_row = ctk.CTkFrame(right_panel, fg_color="transparent")
        lv_row.pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(lv_row, text="基礎 Lv:").pack(side="left")
        self.single_base = ctk.CTkEntry(lv_row, width=65)
        self.single_base.insert(0, "50")
        self.single_base.pack(side="left", padx=(6, 14))

        ctk.CTkLabel(lv_row, text="+值 Lv:").pack(side="left")
        self.single_plus = ctk.CTkEntry(lv_row, width=65)
        self.single_plus.insert(0, "0")
        self.single_plus.pack(side="left", padx=6)

        form_row = ctk.CTkFrame(right_panel, fg_color="transparent")
        form_row.pack(fill="x", padx=12, pady=6)
        ctk.CTkLabel(form_row, text="目前進化形態:").pack(side="left")
        self.single_form_var = ctk.StringVar(value=FORM_OPTIONS[2])
        ctk.CTkOptionMenu(form_row, values=FORM_OPTIONS, variable=self.single_form_var, width=200).pack(
            side="left", padx=8
        )

        # 本能 (Talents) 動態編輯區
        t_header = ctk.CTkFrame(right_panel, fg_color="transparent")
        t_header.pack(fill="x", padx=12, pady=(8, 2))
        ctk.CTkLabel(t_header, text="本能等級 (Talents):", font=ctk.CTkFont(weight="bold")).pack(side="left")
        ctk.CTkButton(t_header, text="本能一鍵全滿", width=105, height=26, command=self._max_all_talents).pack(
            side="right"
        )

        self.talents_container = ctk.CTkFrame(right_panel, fg_color="transparent")
        self.talents_container.pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(self.talents_container, text="（讀取有本能的貓咪後顯示於此）", text_color="gray").pack(anchor="w")

        ctk.CTkButton(
            right_panel,
            text="套用此貓咪的所有修改",
            height=36,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._save_single,
        ).pack(fill="x", padx=12, pady=(10, 12))

    def refresh_cat_catalog(self):
        """載入存檔後建立全貓咪名稱索引"""
        try:
            self.all_cats_cache = self.app.manager.get_all_cat_names()
            self._filter_cat_list()
        except Exception:
            pass

    def _filter_cat_list(self):
        for w in self.cat_list_frame.winfo_children():
            w.destroy()

        kw = self.search_entry.get().strip().lower()
        matched = [
            c for c in self.all_cats_cache
            if not kw or kw in str(c["id"]) or kw in c["name"].lower()
        ]

        for item in matched[:80]:
            cid = item["id"]
            mark = "✓" if item["unlocked"] else "✗"
            label_text = f"[{cid}] {mark} {item['name']}"
            btn = ctk.CTkButton(
                self.cat_list_frame,
                text=label_text,
                anchor="w",
                height=28,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray80", "gray28"),
                command=lambda x=cid: self._select_cat_from_list(x),
            )
            btn.pack(fill="x", pady=1)

        if len(matched) > 80:
            ctk.CTkLabel(
                self.cat_list_frame,
                text=f"...還有 {len(matched) - 80} 筆結果，請輸入更精確的關鍵字",
                text_color="gray",
                font=ctk.CTkFont(size=11),
            ).pack(pady=4)

    def _select_cat_from_list(self, cid: int):
        self.cat_id_entry.delete(0, "end")
        self.cat_id_entry.insert(0, str(cid))
        self._load_single()

    def _unlock_all(self):
        try:
            n = self.app.manager.unlock_all_cats()
            self.refresh_cat_catalog()
            messagebox.showinfo("完成", f"已解鎖全部 {n} 隻貓咪！")
        except Exception as e:
            messagebox.showerror("操作失敗", str(e))

    def _set_all_form(self, form_idx: int):
        try:
            self.app.manager.set_all_cats_form(form_idx)
            messagebox.showinfo("完成", f"已將全體貓咪切換為 {FORM_OPTIONS[form_idx]}！")
        except Exception as e:
            messagebox.showerror("操作失敗", str(e))

    def _apply_all_level(self):
        try:
            base = int(self.all_base.get().strip())
            plus = int(self.all_plus.get().strip())
            self.app.manager.set_all_cats_level(base, plus)
            messagebox.showinfo("完成", f"已將全體貓咪設為 Lv.{base} +{plus}！")
        except Exception as e:
            messagebox.showerror("操作失敗", str(e))

    def _load_single(self):
        try:
            cid = int(self.cat_id_entry.get().strip())
            info = self.app.manager.get_single_cat(cid)
            self.cat_name_label.configure(text=f"目前選中：[{cid}] {info['name']}")
            self.single_unlocked_var.set(info["unlocked"])

            self.single_base.delete(0, "end")
            self.single_base.insert(0, str(info["base"]))

            self.single_plus.delete(0, "end")
            self.single_plus.insert(0, str(info["plus"]))

            form_idx = max(0, min(3, info["form"]))
            self.single_form_var.set(FORM_OPTIONS[form_idx])

            for w in self.talents_container.winfo_children():
                w.destroy()
            self.talent_entries.clear()

            talents = info.get("talents", [])
            if not talents:
                ctk.CTkLabel(self.talents_container, text="（此貓咪無本能或尚未開啟本能資料）", text_color="gray").pack(
                    anchor="w"
                )
            else:
                for t in talents:
                    row = ctk.CTkFrame(self.talents_container, fg_color="transparent")
                    row.pack(fill="x", pady=2)
                    ctk.CTkLabel(row, text=f"{t['name']} (上限 {t['max_level']}):").pack(side="left")
                    ent = ctk.CTkEntry(row, width=55)
                    ent.insert(0, str(t["level"]))
                    ent.pack(side="right")
                    self.talent_entries.append((ent, t["max_level"]))

        except Exception as e:
            messagebox.showerror("讀取失敗", str(e))

    def _max_all_talents(self):
        for ent, max_lv in self.talent_entries:
            ent.delete(0, "end")
            ent.insert(0, str(max_lv))

    def _save_single(self):
        try:
            cid = int(self.cat_id_entry.get().strip())
            unlocked = self.single_unlocked_var.get()
            base = int(self.single_base.get().strip())
            plus = int(self.single_plus.get().strip())
            form_idx = int(self.single_form_var.get().split("-")[0].strip())
            t_levels = [int(ent.get().strip() or 0) for ent, _ in self.talent_entries] if self.talent_entries else None

            self.app.manager.update_single_cat(cid, unlocked, base, plus, form_idx, t_levels)
            self.refresh_cat_catalog()
            messagebox.showinfo("完成", f"已更新編號 {cid} 貓咪的參數設定！")
        except Exception as e:
            messagebox.showerror("儲存失敗", str(e))