import customtkinter as ctk
from tkinter import messagebox


class StagesTab(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self._build()

    def _build(self):
        box1 = ctk.CTkFrame(self)
        box1.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(box1, text="主線故事與全金寶", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(12, 6)
        )
        ctk.CTkLabel(
            box1, text="一鍵通關世界篇、未來篇、宇宙篇全部章節，並刷滿最高級金寶。", text_color="gray"
        ).pack(anchor="w", padx=14, pady=(0, 10))

        ctk.CTkButton(box1, text="主線全通關 + 全最高級金寶", height=38, command=self._clear_story).pack(
            fill="x", padx=14, pady=(0, 14)
        )

        box2 = ctk.CTkFrame(self)
        box2.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(box2, text="傳奇 / 惡魔 / 零傳奇關卡通關", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(12, 8)
        )

        groups = [
            ("傳奇關卡 (SoL) 全 4 星通關", "event_stages"),
            ("真傳奇關卡 (UL) 全 4 星通關", "uncanny"),
            ("零傳奇關卡 (ZL) 全通關", "zero_legends"),
            ("惡魔篇 (Aku Realms) 全通關", "aku"),
        ]
        for label, attr in groups:
            ctk.CTkButton(box2, text=label, height=34, command=lambda a=attr, l=label: self._clear_group(a, l)).pack(
                fill="x", padx=14, pady=5
            )
        ctk.CTkLabel(box2, text="", height=4).pack()

    def _clear_story(self):
        try:
            self.app.manager.clear_all_story_and_treasures(3)
            messagebox.showinfo("完成", "主線章節與最高級金寶已全部完成！")
        except Exception as e:
            messagebox.showerror("執行失敗", str(e))

    def _clear_group(self, attr: str, label: str):
        try:
            self.app.manager.clear_chapter_group(attr, stars=4)
            messagebox.showinfo("完成", f"已完成：{label}")
        except Exception as e:
            messagebox.showerror("執行失敗", str(e))