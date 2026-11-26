import customtkinter as ctk
from tkinter import messagebox


class ResourcesTab(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.entries: dict[str, ctk.CTkEntry] = {}
        self._build()

    def _build(self):
        fields = [
            ("catfood", "貓罐頭 (Cat Food)"),
            ("xp", "經驗值 (XP)"),
            ("np", "NP (Nyanko Points)"),
            ("leadership", "統率力旗幟 (Leadership)"),
            ("normal_tickets", "貓咪轉蛋券 (Normal Tickets)"),
            ("rare_tickets", "稀有轉蛋券 (Rare Tickets)"),
            ("platinum_tickets", "白金轉蛋券 (Platinum Tickets)"),
            ("platinum_shards", "白金碎片 (Platinum Shards)"),
            ("legend_tickets", "傳說轉蛋券 (Legend Tickets)"),
        ]

        for idx, (key, label_text) in enumerate(fields):
            ctk.CTkLabel(self, text=label_text).grid(row=idx, column=0, padx=14, pady=9, sticky="w")
            entry = ctk.CTkEntry(self, width=220, placeholder_text="請先載入存檔")
            entry.grid(row=idx, column=1, padx=14, pady=9, sticky="e")
            self.entries[key] = entry

        self.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(self, text="套用資源數值到記憶體", height=38, command=self.apply_values).grid(
            row=len(fields), column=0, columnspan=2, padx=14, pady=16, sticky="ew"
        )

    def refresh_from_save(self):
        data = self.app.manager.get_basic_resources()
        for key, val in data.items():
            if key in self.entries:
                self.entries[key].delete(0, "end")
                self.entries[key].insert(0, str(val))

    def apply_values(self):
        try:
            values = {k: int(e.get().strip() or 0) for k, e in self.entries.items()}
            self.app.manager.update_basic_resources(values)
            self.app.set_status("基本資源數值已更新（記得點擊右上角匯出或上傳存檔）")
        except ValueError:
            messagebox.showerror("格式錯誤", "所有欄位都必須輸入整數。")
        except Exception as e:
            messagebox.showerror("套用失敗", str(e))