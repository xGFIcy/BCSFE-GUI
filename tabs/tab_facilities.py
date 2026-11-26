import customtkinter as ctk
from tkinter import messagebox

CANNON_NAMES = [
    "0. 普通貓咪砲 (砲身)",
    "1. 緩速砲 (Slow Beam)",
    "2. 鐵壁砲 (Iron Wall)",
    "3. 雷電砲 (Thunderbolt)",
    "4. 水波砲 (Waterblast)",
    "5. 天使砲 (Holy Blast)",
    "6. 破壞砲 (Breakerblast)",
    "7. 詛咒砲 (Curseblast)",
]


class FacilitiesTab(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.cannon_entries: list[list[ctk.CTkEntry]] = []
        self._build()

    def _build(self):
        # ================= 區塊 1：加碼多多探險隊 (Gamatoto) =================
        g_box = ctk.CTkFrame(self)
        g_box.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(g_box, text="加碼多多探險隊 (Gamatoto)", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(12, 8)
        )

        xp_row = ctk.CTkFrame(g_box, fg_color="transparent")
        xp_row.pack(fill="x", padx=14, pady=4)
        ctk.CTkLabel(xp_row, text="探險隊累積 XP:").pack(side="left")
        self.g_xp_entry = ctk.CTkEntry(xp_row, width=160)
        self.g_xp_entry.insert(0, "99999999")
        self.g_xp_entry.pack(side="left", padx=10)
        ctk.CTkButton(
            xp_row,
            text="填入滿級 XP",
            width=110,
            command=lambda: (self.g_xp_entry.delete(0, "end"), self.g_xp_entry.insert(0, "99999999")),
        ).pack(side="left")

        self.g_finish_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(g_box, text="立即完成目前探險 (剩餘時間歸零)", variable=self.g_finish_var).pack(
            anchor="w", padx=14, pady=4
        )

        self.g_helpers_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(g_box, text="將 10 名現役隊員全部替換為傳說助手", variable=self.g_helpers_var).pack(
            anchor="w", padx=14, pady=4
        )

        ctk.CTkButton(
            g_box,
            text="套用加碼多多修改",
            height=36,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._save_gamatoto,
        ).pack(fill="x", padx=14, pady=(8, 14))

        # ================= 區塊 2：貓咪砲開發與工程師 (Ototo) =================
        o_box = ctk.CTkFrame(self)
        o_box.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(o_box, text="貓咪砲開發與工程師 (Ototo)", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(12, 8)
        )

        eng_row = ctk.CTkFrame(o_box, fg_color="transparent")
        eng_row.pack(fill="x", padx=14, pady=4)
        ctk.CTkLabel(eng_row, text="工程師人數 (1~5):").pack(side="left")
        self.eng_entry = ctk.CTkEntry(eng_row, width=80)
        self.eng_entry.insert(0, "5")
        self.eng_entry.pack(side="left", padx=8)

        ctk.CTkButton(
            eng_row,
            text="全部貓咪砲一鍵設為 Lv.30",
            width=180,
            command=lambda: self._fill_all_cannons(30),
        ).pack(side="right")

        grid = ctk.CTkFrame(o_box, fg_color="transparent")
        grid.pack(fill="x", padx=14, pady=6)

        headers = ["貓咪砲種類", "砲身 Lv", "砲台 Lv", "裝飾 Lv"]
        for c_i, h in enumerate(headers):
            ctk.CTkLabel(grid, text=h, font=ctk.CTkFont(weight="bold")).grid(row=0, column=c_i, padx=6, pady=4, sticky="w")

        for r_i, name in enumerate(CANNON_NAMES):
            ctk.CTkLabel(grid, text=name).grid(row=r_i + 1, column=0, padx=6, pady=4, sticky="w")
            row_entries: list[ctk.CTkEntry] = []
            part_count = 1 if r_i == 0 else 3
            for p_i in range(part_count):
                e = ctk.CTkEntry(grid, width=65)
                e.insert(0, "1")
                e.grid(row=r_i + 1, column=p_i + 1, padx=6, pady=4)
                row_entries.append(e)
            self.cannon_entries.append(row_entries)

        ctk.CTkButton(
            o_box,
            text="套用貓咪砲與工程師修改",
            height=36,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._save_ototo,
        ).pack(fill="x", padx=14, pady=(8, 14))

        # ================= 區塊 3：帳號與時間異常修復 =================
        fix_box = ctk.CTkFrame(self)
        fix_box.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(fix_box, text="帳號時間懲罰修復 (HGT00)", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(12, 4)
        )
        ctk.CTkLabel(
            fix_box,
            text="若曾調整系統時間導致統率力不恢復或活動無法顯示，可點擊下方按鈕重置時間檢查紀錄。",
            text_color="gray",
        ).pack(anchor="w", padx=14, pady=(0, 8))

        ctk.CTkButton(
            fix_box,
            text="一鍵修復時間異常懲罰 (HGT00)",
            height=36,
            fg_color="#D97706",
            hover_color="#B45309",
            command=self._fix_time,
        ).pack(fill="x", padx=14, pady=(4, 14))

    def refresh_from_save(self):
        data = self.app.manager.get_ototo_and_gamatoto()
        self.g_xp_entry.delete(0, "end")
        self.g_xp_entry.insert(0, str(data["gamatoto_xp"]))

        self.eng_entry.delete(0, "end")
        self.eng_entry.insert(0, str(data["engineers"]))

        cannons = data["cannons"]
        for idx, row_entries in enumerate(self.cannon_entries):
            if idx < len(cannons):
                parts = cannons[idx]
                for p_i, entry in enumerate(row_entries):
                    entry.delete(0, "end")
                    entry.insert(0, str(parts[p_i] if p_i < len(parts) else 1))

    def _fill_all_cannons(self, lv: int):
        for row_entries in self.cannon_entries:
            for e in row_entries:
                e.delete(0, "end")
                e.insert(0, str(lv))

    def _save_gamatoto(self):
        try:
            xp = int(self.g_xp_entry.get().strip())
            self.app.manager.update_gamatoto(
                xp=xp,
                finish_now=self.g_finish_var.get(),
                fill_legend_helpers=self.g_helpers_var.get(),
            )
            messagebox.showinfo("完成", "已更新加碼多多探險隊設定！")
        except Exception as e:
            messagebox.showerror("套用失敗", str(e))

    def _save_ototo(self):
        try:
            eng = int(self.eng_entry.get().strip())
            levels = [[int(e.get().strip() or 1) for e in row] for row in self.cannon_entries]
            self.app.manager.update_ototo_cannons(eng, levels)
            messagebox.showinfo("完成", "已更新貓咪砲與工程師設定！")
        except Exception as e:
            messagebox.showerror("套用失敗", str(e))

    def _fix_time(self):
        try:
            self.app.manager.fix_time_errors()
            messagebox.showinfo("修復完成", "已清除時間變更異常紀錄！")
        except Exception as e:
            messagebox.showerror("修復失敗", str(e))