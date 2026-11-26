import os
import sys
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path


def _get_dev_test_save() -> Path | None:
    """僅在非打包開發模式下，且測試存檔實際存在時回傳路徑"""
    if getattr(sys, "frozen", False):
        return None
    env_path = os.environ.get("BCSFE_TEST_SAVE", "").strip()
    if env_path:
        p = Path(env_path).expanduser()
        return p if p.exists() else None
    default_dl = Path.home() / "Downloads" / "SAVE_DATA"
    return default_dl if default_dl.exists() else None


class AccountTab(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.dev_save_path = _get_dev_test_save()
        self._build()

    def _build(self):
        # 區塊 A：本地存檔
        local_box = ctk.CTkFrame(self)
        local_box.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(local_box, text="本地存檔 (SAVE_DATA)", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 4)
        )

        # 僅在本機開發測試環境顯示「預設測試路徑」與「一鍵載入預設存檔」
        if self.dev_save_path is not None:
            path_row = ctk.CTkFrame(local_box, fg_color="transparent")
            path_row.pack(fill="x", padx=14, pady=(2, 6))
            ctk.CTkLabel(path_row, text="預設測試路徑:").pack(side="left")
            self.default_path_entry = ctk.CTkEntry(path_row)
            self.default_path_entry.insert(0, str(self.dev_save_path))
            self.default_path_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))

            btn_local_row = ctk.CTkFrame(local_box, fg_color="transparent")
            btn_local_row.pack(fill="x", padx=14, pady=(2, 12))

            ctk.CTkButton(
                btn_local_row,
                text="一鍵載入預設存檔",
                height=34,
                fg_color="#16A34A",
                hover_color="#15803D",
                command=self._on_load_default,
            ).pack(side="left", fill="x", expand=True, padx=(0, 6))

            ctk.CTkButton(
                btn_local_row,
                text="瀏覽其他存檔...",
                height=34,
                command=self._on_load_local,
            ).pack(side="right", fill="x", expand=True, padx=(6, 0))
        else:
            self.default_path_entry = None
            ctk.CTkButton(
                local_box,
                text="選擇本地 SAVE_DATA 存檔...",
                height=36,
                command=self._on_load_local,
            ).pack(fill="x", padx=14, pady=(4, 12))

        # 區塊 B：引繼碼下載
        dl_box = ctk.CTkFrame(self)
        dl_box.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(dl_box, text="1. 從伺服器下載存檔 (輸入舊引繼碼)", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 6)
        )

        grid = ctk.CTkFrame(dl_box, fg_color="transparent")
        grid.pack(fill="x", padx=14, pady=2)

        ctk.CTkLabel(grid, text="引繼碼 (Transfer Code):").grid(row=0, column=0, sticky="w", pady=3)
        self.tc_entry = ctk.CTkEntry(grid, width=220)
        self.tc_entry.grid(row=0, column=1, sticky="e", pady=3)

        ctk.CTkLabel(grid, text="認證碼 (Confirmation Code):").grid(row=1, column=0, sticky="w", pady=3)
        self.cc_entry = ctk.CTkEntry(grid, width=220)
        self.cc_entry.grid(row=1, column=1, sticky="e", pady=3)

        ctk.CTkLabel(grid, text="地區版本 (tw / jp / en / kr):").grid(row=2, column=0, sticky="w", pady=3)
        self.region_var = ctk.StringVar(value="tw")
        ctk.CTkOptionMenu(grid, values=["tw", "jp", "en", "kr"], variable=self.region_var, width=220).grid(
            row=2, column=1, sticky="e", pady=3
        )

        ctk.CTkLabel(grid, text="遊戲版本 (例如 15.7.0):").grid(row=3, column=0, sticky="w", pady=3)
        self.gv_entry = ctk.CTkEntry(grid, width=220)
        self.gv_entry.insert(0, "15.7.0")
        self.gv_entry.grid(row=3, column=1, sticky="e", pady=3)
        grid.grid_columnconfigure(1, weight=1)

        self.dl_btn = ctk.CTkButton(dl_box, text="從伺服器下載存檔", height=34, command=self._on_download)
        self.dl_btn.pack(fill="x", padx=14, pady=(6, 12))

        # 區塊 C：上傳取得新引繼碼與認證碼
        ul_box = ctk.CTkFrame(self)
        ul_box.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(ul_box, text="2. 上傳存檔並取得「新引繼碼與認證碼」", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 6)
        )

        res_grid = ctk.CTkFrame(ul_box, fg_color="transparent")
        res_grid.pack(fill="x", padx=14, pady=4)

        ctk.CTkLabel(res_grid, text="新引繼碼:").grid(row=0, column=0, sticky="w", pady=3)
        self.new_tc_entry = ctk.CTkEntry(res_grid, width=200, placeholder_text="上傳後自動顯示於此")
        self.new_tc_entry.grid(row=0, column=1, sticky="e", padx=(8, 6), pady=3)
        ctk.CTkButton(res_grid, text="複製", width=60, command=lambda: self._copy_text(self.new_tc_entry.get())).grid(
            row=0, column=2, pady=3
        )

        ctk.CTkLabel(res_grid, text="新認證碼:").grid(row=1, column=0, sticky="w", pady=3)
        self.new_cc_entry = ctk.CTkEntry(res_grid, width=200, placeholder_text="上傳後自動顯示於此")
        self.new_cc_entry.grid(row=1, column=1, sticky="e", padx=(8, 6), pady=3)
        ctk.CTkButton(res_grid, text="複製", width=60, command=lambda: self._copy_text(self.new_cc_entry.get())).grid(
            row=1, column=2, pady=3
        )
        res_grid.grid_columnconfigure(1, weight=1)

        self.ul_btn = ctk.CTkButton(
            ul_box,
            text="上傳目前存檔並取得新引繼碼 + 認證碼",
            height=36,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._on_upload,
        )
        self.ul_btn.pack(fill="x", padx=14, pady=(6, 12))

    def refresh_from_save(self):
        """載入任何存檔後，自動將 UI 的地區與版本欄同步為該存檔的真實數值"""
        meta = self.app.manager.get_account_meta()
        if meta["cc"] in ("tw", "jp", "en", "kr"):
            self.region_var.set(meta["cc"])
        if meta["gv"]:
            self.gv_entry.delete(0, "end")
            self.gv_entry.insert(0, meta["gv"])

    def _copy_text(self, text: str):
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.app.set_status(f"已複製到剪貼簿：{text}")

    def _on_load_default(self):
        if self.default_path_entry is None:
            return
        raw_path = self.default_path_entry.get().strip()
        if not raw_path:
            messagebox.showwarning("路徑為空", "請輸入預設測試存檔路徑。")
            return
        path = Path(raw_path)
        if not path.exists():
            messagebox.showerror("找不到檔案", f"指定的路徑不存在：\n{path}")
            return
        try:
            self.app.manager.load_local(path)
            self.app.on_save_loaded(path.name)
        except Exception as e:
            messagebox.showerror("載入失敗", str(e))

    def _on_load_local(self):
        initial_dir = str(self.dev_save_path.parent) if self.dev_save_path else None
        path = filedialog.askopenfilename(title="選擇 SAVE_DATA", initialdir=initial_dir)
        if not path:
            return
        try:
            self.app.manager.load_local(path)
            self.app.on_save_loaded(Path(path).name)
        except Exception as e:
            messagebox.showerror("載入失敗", str(e))

    def _on_download(self):
        tc = self.tc_entry.get().strip()
        cc = self.cc_entry.get().strip()
        if not tc or not cc:
            messagebox.showwarning("欄位未填", "請輸入引繼碼與認證碼。")
            return

        self.dl_btn.configure(state="disabled", text="連線下載中...")

        def worker():
            try:
                self.app.manager.download_from_codes(tc, cc, self.region_var.get(), self.gv_entry.get())
                self.after(0, lambda: self.app.on_save_loaded(f"線上存檔 ({tc})"))
                self.after(0, lambda: messagebox.showinfo("成功", "已成功從伺服器下載存檔！"))
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda msg=err_msg: messagebox.showerror("下載失敗", msg))
            finally:
                self.after(0, lambda: self.dl_btn.configure(state="normal", text="從伺服器下載存檔"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_upload(self):
        self.ul_btn.configure(state="disabled", text="正在上傳至伺服器...")

        def worker():
            try:
                self.after(0, self.app.sync_resources_to_manager)
                tc, cc = self.app.manager.upload_for_codes()

                def update_ui():
                    self.new_tc_entry.delete(0, "end")
                    self.new_tc_entry.insert(0, tc)
                    self.new_cc_entry.delete(0, "end")
                    self.new_cc_entry.insert(0, cc)
                    self.app.set_status(f"上傳成功！新引繼碼：{tc} / 認證碼：{cc}")
                    messagebox.showinfo(
                        "上傳成功 — 請保存代碼",
                        f"新引繼碼 (Transfer Code)：{tc}\n新認證碼 (Confirmation Code)：{cc}",
                    )

                self.after(0, update_ui)
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda msg=err_msg: messagebox.showerror("上傳失敗", msg))
            finally:
                self.after(0, lambda: self.ul_btn.configure(state="normal", text="上傳目前存檔並取得新引繼碼 + 認證碼"))

        threading.Thread(target=worker, daemon=True).start()