import os
import sys
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
from i18n import t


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
        ctk.CTkLabel(local_box, text=t("acc_local_title"), font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 4)
        )

        # 僅在本機開發測試環境顯示「預設測試路徑」與「一鍵載入預設存檔」
        if self.dev_save_path is not None:
            path_row = ctk.CTkFrame(local_box, fg_color="transparent")
            path_row.pack(fill="x", padx=14, pady=(2, 6))
            ctk.CTkLabel(path_row, text=t("acc_dev_path")).pack(side="left")
            self.default_path_entry = ctk.CTkEntry(path_row)
            self.default_path_entry.insert(0, str(self.dev_save_path))
            self.default_path_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))

            btn_local_row = ctk.CTkFrame(local_box, fg_color="transparent")
            btn_local_row.pack(fill="x", padx=14, pady=(2, 12))

            ctk.CTkButton(
                btn_local_row,
                text=t("acc_load_default"),
                height=34,
                fg_color="#16A34A",
                hover_color="#15803D",
                command=self._on_load_default,
            ).pack(side="left", fill="x", expand=True, padx=(0, 6))

            ctk.CTkButton(
                btn_local_row,
                text=t("acc_browse_other"),
                height=34,
                command=self._on_load_local,
            ).pack(side="right", fill="x", expand=True, padx=(6, 0))
        else:
            self.default_path_entry = None
            ctk.CTkButton(
                local_box,
                text=t("acc_select_local"),
                height=36,
                command=self._on_load_local,
            ).pack(fill="x", padx=14, pady=(4, 12))

        # 區塊 B：引繼碼下載
        dl_box = ctk.CTkFrame(self)
        dl_box.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(dl_box, text=t("acc_dl_title"), font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 6)
        )

        grid = ctk.CTkFrame(dl_box, fg_color="transparent")
        grid.pack(fill="x", padx=14, pady=2)

        ctk.CTkLabel(grid, text=t("acc_tc_label")).grid(row=0, column=0, sticky="w", pady=3)
        self.tc_entry = ctk.CTkEntry(grid, width=220)
        self.tc_entry.grid(row=0, column=1, sticky="e", pady=3)

        ctk.CTkLabel(grid, text=t("acc_cc_label")).grid(row=1, column=0, sticky="w", pady=3)
        self.cc_entry = ctk.CTkEntry(grid, width=220)
        self.cc_entry.grid(row=1, column=1, sticky="e", pady=3)

        ctk.CTkLabel(grid, text=t("acc_region_label")).grid(row=2, column=0, sticky="w", pady=3)
        self.region_var = ctk.StringVar(value="tw")
        ctk.CTkOptionMenu(grid, values=["tw", "jp", "en", "kr"], variable=self.region_var, width=220).grid(
            row=2, column=1, sticky="e", pady=3
        )

        ctk.CTkLabel(grid, text=t("acc_gv_label")).grid(row=3, column=0, sticky="w", pady=3)
        self.gv_entry = ctk.CTkEntry(grid, width=220)
        self.gv_entry.insert(0, "15.7.0")
        self.gv_entry.grid(row=3, column=1, sticky="e", pady=3)
        grid.grid_columnconfigure(1, weight=1)

        self.dl_btn = ctk.CTkButton(dl_box, text=t("acc_dl_btn"), height=34, command=self._on_download)
        self.dl_btn.pack(fill="x", padx=14, pady=(6, 12))

        # 區塊 C：上傳取得新引繼碼與認證碼
        ul_box = ctk.CTkFrame(self)
        ul_box.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(ul_box, text=t("acc_ul_title"), font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 6)
        )

        res_grid = ctk.CTkFrame(ul_box, fg_color="transparent")
        res_grid.pack(fill="x", padx=14, pady=4)

        ctk.CTkLabel(res_grid, text=t("acc_new_tc")).grid(row=0, column=0, sticky="w", pady=3)
        self.new_tc_entry = ctk.CTkEntry(res_grid, width=200, placeholder_text=t("acc_new_code_ph"))
        self.new_tc_entry.grid(row=0, column=1, sticky="e", padx=(8, 6), pady=3)
        ctk.CTkButton(
            res_grid, text=t("acc_copy_btn"), width=60, command=lambda: self._copy_text(self.new_tc_entry.get())
        ).grid(row=0, column=2, pady=3)

        ctk.CTkLabel(res_grid, text=t("acc_new_cc")).grid(row=1, column=0, sticky="w", pady=3)
        self.new_cc_entry = ctk.CTkEntry(res_grid, width=200, placeholder_text=t("acc_new_code_ph"))
        self.new_cc_entry.grid(row=1, column=1, sticky="e", padx=(8, 6), pady=3)
        ctk.CTkButton(
            res_grid, text=t("acc_copy_btn"), width=60, command=lambda: self._copy_text(self.new_cc_entry.get())
        ).grid(row=1, column=2, pady=3)
        res_grid.grid_columnconfigure(1, weight=1)

        self.ul_btn = ctk.CTkButton(
            ul_box,
            text=t("acc_ul_btn"),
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
        self.app.set_status(t("acc_copied_status", text=text))

    def _on_load_default(self):
        if self.default_path_entry is None:
            return
        raw_path = self.default_path_entry.get().strip()
        if not raw_path:
            messagebox.showwarning(t("acc_empty_path_title"), t("acc_empty_path_msg"))
            return
        path = Path(raw_path)
        if not path.exists():
            messagebox.showerror(t("acc_not_found_title"), t("acc_not_found_msg", path=path))
            return
        try:
            self.app.manager.load_local(path)
            self.app.on_save_loaded(path.name)
        except Exception as e:
            messagebox.showerror(t("dlg_load_fail"), str(e))

    def _on_load_local(self):
        initial_dir = str(self.dev_save_path.parent) if self.dev_save_path else None
        path = filedialog.askopenfilename(title=t("acc_open_dialog_title"), initialdir=initial_dir)
        if not path:
            return
        try:
            self.app.manager.load_local(path)
            self.app.on_save_loaded(Path(path).name)
        except Exception as e:
            messagebox.showerror(t("dlg_load_fail"), str(e))

    def _on_download(self):
        tc = self.tc_entry.get().strip()
        cc = self.cc_entry.get().strip()
        if not tc or not cc:
            messagebox.showwarning(t("acc_missing_codes_title"), t("acc_missing_codes_msg"))
            return

        self.dl_btn.configure(state="disabled", text=t("acc_dl_busy"))

        def worker():
            try:
                self.app.manager.download_from_codes(tc, cc, self.region_var.get(), self.gv_entry.get())
                self.after(0, lambda: self.app.on_save_loaded(t("acc_online_source_fmt", tc=tc)))
                self.after(0, lambda: messagebox.showinfo(t("acc_dl_ok_title"), t("acc_dl_ok_msg")))
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda msg=err_msg: messagebox.showerror(t("acc_dl_fail_title"), msg))
            finally:
                self.after(0, lambda: self.dl_btn.configure(state="normal", text=t("acc_dl_btn")))

        threading.Thread(target=worker, daemon=True).start()

    def _on_upload(self):
        self.ul_btn.configure(state="disabled", text=t("acc_ul_busy"))

        def worker():
            try:
                self.after(0, self.app.sync_resources_to_manager)
                tc, cc = self.app.manager.upload_for_codes()

                def update_ui():
                    self.new_tc_entry.delete(0, "end")
                    self.new_tc_entry.insert(0, tc)
                    self.new_cc_entry.delete(0, "end")
                    self.new_cc_entry.insert(0, cc)
                    self.app.set_status(t("acc_ul_status_fmt", tc=tc, cc=cc))
                    messagebox.showinfo(
                        t("acc_ul_ok_title"),
                        t("acc_ul_ok_msg", tc=tc, cc=cc),
                    )

                self.after(0, update_ui)
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda msg=err_msg: messagebox.showerror(t("acc_ul_fail_title"), msg))
            finally:
                self.after(0, lambda: self.ul_btn.configure(state="normal", text=t("acc_ul_btn")))

        threading.Thread(target=worker, daemon=True).start()