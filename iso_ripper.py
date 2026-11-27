import os
import platform
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class IsoRipperApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Disc to ISO Ripper")
        self.root.geometry("480x280")
        self.root.resizable(False, False)

        self.is_ripping = False
        self.cancel_requested = False

        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 15, "pady": 8}

        # Source Drive Selection
        tk.Label(self.root, text="Optical Drive Path:").grid(
            row=0, column=0, sticky="w", **pad
        )
        self.drive_var = tk.StringVar(value=self._get_default_drive())
        self.drive_entry = tk.Entry(
            self.root, textvariable=self.drive_var, width=32
        )
        self.drive_entry.grid(row=0, column=1, sticky="w", **pad)

        # Output ISO Path
        tk.Label(self.root, text="Save ISO As:").grid(
            row=1, column=0, sticky="w", **pad
        )
        self.out_var = tk.StringVar()
        self.out_entry = tk.Entry(
            self.root, textvariable=self.out_var, width=32
        )
        self.out_entry.grid(row=1, column=1, sticky="w", **pad)

        self.browse_btn = tk.Button(
            self.root, text="Browse...", command=self._browse_output
        )
        self.browse_btn.grid(row=1, column=2, padx=5, pady=8)

        # Progress Bar & Status
        self.progress = ttk.Progressbar(
            self.root, orient="horizontal", length=440, mode="indeterminate"
        )
        self.progress.grid(row=2, column=0, columnspan=3, padx=15, pady=15)

        self.status_var = tk.StringVar(
            value="Ready. Insert disc and verify drive path."
        )
        tk.Label(
            self.root, textvariable=self.status_var, fg="#333333"
        ).grid(row=3, column=0, columnspan=3, padx=15)

        # Action Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.grid(row=4, column=0, columnspan=3, pady=15)

        self.start_btn = tk.Button(
            btn_frame,
            text="Create ISO",
            width=14,
            command=self._start_rip,
        )
        self.start_btn.pack(side="left", padx=10)

        self.cancel_btn = tk.Button(
            btn_frame,
            text="Cancel",
            width=14,
            state="disabled",
            command=self._cancel_rip,
        )
        self.cancel_btn.pack(side="left", padx=10)

    def _get_default_drive(self):
        system = platform.system()
        if system == "Windows":
            return r"\\.\D:"
        elif system == "Linux":
            return "/dev/sr0"
        elif system == "Darwin":  # macOS
            return "/dev/disk2"
        return ""

    def _browse_output(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".iso",
            filetypes=[("ISO Image", "*.iso"), ("All Files", "*.*")],
            title="Save ISO Image",
        )
        if path:
            self.out_var.set(path)

    def _start_rip(self):
        drive = self.drive_var.get().strip()
        output = self.out_var.get().strip()

        if not drive or not output:
            messagebox.showwarning(
                "Missing Info", "Please specify both the drive path and output file."
            )
            return

        self.is_ripping = True
        self.cancel_requested = False
        self.start_btn.config(state="disabled")
        self.browse_btn.config(state="disabled")
        self.drive_entry.config(state="disabled")
        self.cancel_btn.config(state="normal")
        self.progress.start(15)

        threading.Thread(
            target=self._rip_worker, args=(drive, output), daemon=True
        ).start()

    def _cancel_rip(self):
        self.cancel_requested = True
        self.status_var.set("Cancelling...")
        self.cancel_btn.config(state="disabled")

    def _rip_worker(self, drive_path, output_path):
        # Standard optical disc sector size is 2048 bytes (1 MB = 512 sectors)
        chunk_size = 2048 * 512
        bytes_copied = 0

        try:
            with open(drive_path, "rb") as src, open(output_path, "wb") as dst:
                while not self.cancel_requested:
                    data = src.read(chunk_size)
                    if not data:
                        break
                    dst.write(data)
                    bytes_copied += len(data)
                    mb_copied = bytes_copied / (1024 * 1024)
                    self.root.after(
                        0,
                        self.status_var.set,
                        f"Reading disc... {mb_copied:.1f} MB copied",
                    )

            if self.cancel_requested:
                if os.path.exists(output_path):
                    os.remove(output_path)
                self._finish("Rip cancelled.")
            else:
                self._finish(
                    f"Done! Created ISO ({bytes_copied / (1024**2):.1f} MB)."
                )
                self.root.after(
                    0,
                    messagebox.showinfo,
                    "Success",
                    "ISO image created successfully.",
                )

        except PermissionError:
            self._finish("Error: Permission denied.")
            self.root.after(
                0,
                messagebox.showerror,
                "Permission Error",
                "Access denied. Run the script as Administrator (Windows) or with sudo (Linux/macOS).",
            )
        except Exception as e:
            self._finish("Error occurred.")
            self.root.after(0, messagebox.showerror, "Error", str(e))

    def _finish(self, status_msg):
        def reset_ui():
            self.is_ripping = False
            self.progress.stop()
            self.status_var.set(status_msg)
            self.start_btn.config(state="normal")
            self.browse_btn.config(state="normal")
            self.drive_entry.config(state="normal")
            self.cancel_btn.config(state="disabled")

        self.root.after(0, reset_ui)


if __name__ == "__main__":
    root = tk.Tk()
    app = IsoRipperApp(root)
    root.mainloop()
