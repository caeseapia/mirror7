import os
import sys
import json
import time
import subprocess
import threading
import customtkinter as ctk
from tkinter import messagebox

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENGINE_DIR = os.path.join(BASE_DIR, "engine")
ENGINE_EXE = os.path.join(ENGINE_DIR, "mirror.exe")
ENGINE_SERVER = os.path.join(ENGINE_DIR, "mirror-server")
ADB_EXE = os.path.join(ENGINE_DIR, "adb.exe")
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

DEFAULT_CONFIG = {
    "display_mode": "phone_desktop_scaled", # "phone_desktop_scaled", "phone_native", "new_display"
    "keyboard_mode": "uhid",
    "mouse_mode": "sdk",
    "turn_screen_off": True,
    "stay_awake": True,
    "fullscreen": False,
    "video_bitrate": "16M",
    "video_codec": "h264",
    "video_buffer": "0",
    "max_fps": "60",
    "audio": True
}

def load_config():
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return {**DEFAULT_CONFIG, **json.load(f)}
        except Exception:
            pass
    return DEFAULT_CONFIG.copy()

def save_config(cfg):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4)
    except Exception as e:
        print(f"Error saving config: {e}")

class Mirror7App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.cfg = load_config()
        self.engine_process = None

        # Window Appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("mirror7")
        self.geometry("860x600")
        self.minsize(800, 540)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._create_sidebar()
        self._create_main_content()
        self._refresh_devices_thread()

    def _create_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1)

        self.logo_badge = ctk.CTkLabel(
            self.sidebar_frame,
            text="7",
            width=48,
            height=48,
            corner_radius=12,
            fg_color="#1f538d",
            text_color="#ffffff",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        self.logo_badge.grid(row=0, column=0, padx=20, pady=(22, 6))

        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="mirror7", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.logo_label.grid(row=1, column=0, padx=20, pady=(0, 2))

        self.subtitle_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="Phone to Desktop, Wirelessly", 
            font=ctk.CTkFont(size=11, slant="italic"),
            text_color="gray70"
        )
        self.subtitle_label.grid(row=2, column=0, padx=20, pady=(0, 16))

        # Device connection indicator
        self.device_status_lbl = ctk.CTkLabel(
            self.sidebar_frame,
            text="● Searching for device...",
            font=ctk.CTkFont(size=12),
            text_color="#FFA500"
        )
        self.device_status_lbl.grid(row=3, column=0, padx=15, pady=(5, 5))

        self.device_combo = ctk.CTkComboBox(
            self.sidebar_frame,
            values=["No devices found"],
            state="readonly"
        )
        self.device_combo.grid(row=4, column=0, padx=15, pady=(0, 10))

        self.btn_refresh = ctk.CTkButton(
            self.sidebar_frame,
            text="🔄 Refresh Devices",
            command=self._refresh_devices_thread,
            fg_color="#333333",
            hover_color="#444444"
        )
        self.btn_refresh.grid(row=5, column=0, padx=15, pady=5)

        self.btn_wifi = ctk.CTkButton(
            self.sidebar_frame,
            text="📶 Enable Wireless Mode",
            command=self._enable_wireless_thread,
            fg_color="#0e7490",
            hover_color="#155e75"
        )
        self.btn_wifi.grid(row=6, column=0, padx=15, pady=5)

        # Launch Button
        self.btn_launch = ctk.CTkButton(
            self.sidebar_frame,
            text="🚀 START DESKTOP",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#1f538d",
            hover_color="#14375e",
            height=46,
            command=self.toggle_session
        )
        self.btn_launch.grid(row=7, column=0, padx=15, pady=(20, 10))

        self.status_bar = ctk.CTkLabel(
            self.sidebar_frame,
            text="Ready to launch",
            font=ctk.CTkFont(size=11),
            text_color="gray60"
        )
        self.status_bar.grid(row=8, column=0, padx=10, pady=5)

    def _create_main_content(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.tab_display = self.tabview.add("🖥️ Display & Phone UI")
        self.tab_input = self.tabview.add("⌨️ Keyboard & Gestures")
        self.tab_performance = self.tabview.add("🚀 Stream Performance")
        self.tab_guide = self.tabview.add("❓ How to Use")

        self._setup_display_tab()
        self._setup_input_tab()
        self._setup_performance_tab()
        self._setup_guide_tab()

    def _setup_display_tab(self):
        lbl = ctk.CTkLabel(
            self.tab_display, 
            text="Select How Android Displays on Your PC:", 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        lbl.pack(anchor="w", padx=15, pady=(15, 5))

        self.mode_var = ctk.StringVar(value=self.cfg.get("display_mode", "phone_desktop_scaled"))

        modes = [
            ("Native Phone Desktop (Widescreen + Real Phone Status Bar)", "phone_desktop_scaled",
             "Transforms your phone's real screen into 16:9 widescreen desktop. You see your actual Android status bar (Battery, Wi-Fi, Bluetooth) and swiping from the top reveals your exact phone Notification / Control Center! Automatically resets when disconnected."),
            ("Original Phone Screen (Portrait)", "phone_native",
             "Standard mirror of your phone exactly as it is."),
            ("Secondary Virtual Display", "new_display",
             "Runs as a clean headless secondary display without touching phone screen.")
        ]

        for text, val, desc in modes:
            rb = ctk.CTkRadioButton(
                self.tab_display,
                text=text,
                variable=self.mode_var,
                value=val,
                command=self._on_setting_changed
            )
            rb.pack(anchor="w", padx=25, pady=(10, 2))
            d_lbl = ctk.CTkLabel(
                self.tab_display,
                text=desc,
                font=ctk.CTkFont(size=11),
                text_color="gray60",
                wraplength=520,
                justify="left"
            )
            d_lbl.pack(anchor="w", padx=50, pady=(0, 6))

        # Checkboxes
        self.fullscreen_var = ctk.BooleanVar(value=self.cfg.get("fullscreen", False))
        cb_fs = ctk.CTkCheckBox(self.tab_display, text="Open in Fullscreen Mode (F11 to toggle)", variable=self.fullscreen_var, command=self._on_setting_changed)
        cb_fs.pack(anchor="w", padx=20, pady=(15, 8))

        self.turn_off_screen_var = ctk.BooleanVar(value=self.cfg.get("turn_screen_off", True))
        cb_off = ctk.CTkCheckBox(self.tab_display, text="Turn off physical phone screen during session (Saves battery & heat)", variable=self.turn_off_screen_var, command=self._on_setting_changed)
        cb_off.pack(anchor="w", padx=20, pady=8)

    def _setup_input_tab(self):
        lbl = ctk.CTkLabel(
            self.tab_input, 
            text="Mouse Gestures & Desktop Shortcuts:", 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        lbl.pack(anchor="w", padx=15, pady=(15, 5))

        info_box = ctk.CTkTextbox(self.tab_input, height=180)
        info_box.pack(fill="x", padx=15, pady=10)
        info_box.insert("0.0", 
            "📲 Phone Status Bar & Notification Gestures:\n"
            "• Drag down from the very top edge of the window with mouse → Pulls your real phone notification shade & quick settings tiles (Wi-Fi, Bluetooth, Torch, etc.)!\n"
            "• Alt + N (or 5th mouse click): Instantly expands phone notifications\n"
            "• Alt + Shift + N: Collapses notifications shade\n"
            "• Alt + B / Right-click: Back gesture\n"
            "• Alt + H / Middle-click: Home gesture\n\n"
            "📝 Text Selection & Shortcuts:\n"
            "• Double-click or hold first word, then drag to select multiple lines/paragraphs.\n"
            "• Shift + Click: Selects entire range between two clicks.\n"
            "• Ctrl+C (Copy), Ctrl+V (Paste), Ctrl+A (Select All), Ctrl+F (Find in Page).\n"
            "• Alt+Tab: Switch between apps | Windows Key: Open phone apps.\n"
        )
        info_box.configure(state="disabled")

        self.stay_awake_var = ctk.BooleanVar(value=self.cfg.get("stay_awake", True))
        cb_awake = ctk.CTkCheckBox(self.tab_input, text="Keep Device Awake While Connected", variable=self.stay_awake_var, command=self._on_setting_changed)
        cb_awake.pack(anchor="w", padx=20, pady=10)

    def _setup_performance_tab(self):
        lbl = ctk.CTkLabel(
            self.tab_performance, 
            text="Streaming Quality & Low Latency:", 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        lbl.pack(anchor="w", padx=15, pady=(15, 10))

        perf_frame = ctk.CTkFrame(self.tab_performance)
        perf_frame.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(perf_frame, text="Bitrate:").grid(row=0, column=0, padx=15, pady=10, sticky="w")
        self.bitrate_combo = ctk.CTkComboBox(
            perf_frame,
            values=["8M (Fastest)", "16M (High Quality)", "24M (Ultra Quality)", "32M (Lossless Look)"],
            command=self._on_setting_changed
        )
        cur_bitrate = self.cfg.get("video_bitrate", "16M")
        matched_br = [v for v in self.bitrate_combo._values if v.startswith(cur_bitrate)]
        self.bitrate_combo.set(matched_br[0] if matched_br else cur_bitrate)
        self.bitrate_combo.grid(row=0, column=1, padx=15, pady=10)

        ctk.CTkLabel(perf_frame, text="Max Frame Rate:").grid(row=0, column=2, padx=15, pady=10, sticky="w")
        self.fps_combo = ctk.CTkComboBox(
            perf_frame,
            values=["60 fps (Smooth)", "90 fps", "120 fps", "30 fps"],
            command=self._on_setting_changed
        )
        cur_fps = self.cfg.get("max_fps", "60")
        matched_fps = [v for v in self.fps_combo._values if v.startswith(cur_fps)]
        self.fps_combo.set(matched_fps[0] if matched_fps else cur_fps)
        self.fps_combo.grid(row=0, column=3, padx=15, pady=10)

        buf_frame = ctk.CTkFrame(self.tab_performance)
        buf_frame.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(buf_frame, text="Video Buffer (Latency):").grid(row=0, column=0, padx=15, pady=10, sticky="w")
        self.buf_combo = ctk.CTkComboBox(
            buf_frame,
            values=["0 ms (Zero Latency Instant)", "10 ms (Smooth)", "25 ms", "50 ms"],
            command=self._on_setting_changed
        )
        cur_buf = self.cfg.get("video_buffer", "0")
        matched_buf = [v for v in self.buf_combo._values if v.startswith(cur_buf)]
        self.buf_combo.set(matched_buf[0] if matched_buf else "0 ms (Zero Latency Instant)")
        self.buf_combo.grid(row=0, column=1, padx=15, pady=10)

        self.audio_var = ctk.BooleanVar(value=self.cfg.get("audio", True))
        cb_audio = ctk.CTkCheckBox(self.tab_performance, text="Forward Device Audio to PC Speakers", variable=self.audio_var, command=self._on_setting_changed)
        cb_audio.pack(anchor="w", padx=20, pady=15)

    def _setup_guide_tab(self):
        lbl = ctk.CTkLabel(
            self.tab_guide,
            text="mirror7 — Setup & Quick User Guide",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        lbl.pack(anchor="w", padx=15, pady=(15, 8))

        guide_box = ctk.CTkTextbox(self.tab_guide, wrap="word", font=ctk.CTkFont(size=12))
        guide_box.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        guide_box.insert("0.0",
            "1️⃣ FIRST-TIME PHONE SETUP (One-Time)\n"
            "• On your Android phone, open Settings → About Phone.\n"
            "• Tap 'Build Number' 7 times until Developer Options is unlocked.\n"
            "• Go to Settings → Developer Options and enable 'USB Debugging'.\n\n"
            "2️⃣ CONNECT & LAUNCH (USB)\n"
            "• Plug your phone into your PC with a USB cable.\n"
            "• Tap 'Allow' on the USB Debugging prompt on your phone screen.\n"
            "• Click '🔄 Refresh Devices' if your phone isn't listed yet.\n"
            "• Click '🚀 START DESKTOP' to launch mirror7.\n\n"
            "3️⃣ GO WIRELESS (WI-FI MODE)\n"
            "• Make sure your phone and PC are on the SAME Wi-Fi network.\n"
            "• Plug in via USB once and click '📶 Enable Wireless Mode'.\n"
            "• Once it says connected, unplug the USB cable and click '🚀 START DESKTOP'.\n"
            "•REMEMBER WHILE ON WIRELESS MODE IT MAY LAG SO MUCH , YOU MIGHT BE RAIGBAITED IF YOU DONT HAVE SOME INSANE WIFI OTHERWISE SWTICH TO USB MODE'.\n\n"
            "4️⃣ DESKTOP CONTROLS & SHORTCUTS\n"
            "• Right-Click: Back  |  Middle-Click: Home  |  4th Mouse Button: App Switcher\n"
            "• Drag down from top edge (or Alt + N): Pulls Notification & Quick Settings shade.\n"
            "• Alt + Shift + N: Collapse Notification shade.\n"
            "• Select Text: Double-click / hold first word and drag, or Shift + Click.\n"
            "• Shortcuts: Ctrl+C (Copy), Ctrl+V (Paste), Ctrl+A (Select All), Ctrl+F (Find), Alt+Tab (Switch Apps), F11 (Fullscreen).\n\n"
            "5️⃣ IMPORTANT: SAFE DISCONNECT\n"
            "• Always click '⏹ STOP SESSION' before unplugging your USB cable so your phone returns to normal portrait mode.\n"
            "• If you accidentally unplugged early, plug the cable back in and double-click 'reset_phone_screen.bat' in the mirror7 folder.\n\n"
            "☕ ABOUT DEV\n"
            "• Dev (@caeseapia on X) — Buy me a coffee if this software helped you!\n"
            "• Solana: 6FFCKaNdgsqZtusYaXAvBB2gv3cQg95WUHvpZ7dgvYQA\n"
            "• ETH: 0x2ad663d19Fe91cDf38B32903D05D8ed0C0b7FB98\n"
        )
        guide_box.configure(state="disabled")

    def _on_setting_changed(self, *args):
        self.cfg["display_mode"] = self.mode_var.get()
        self.cfg["fullscreen"] = self.fullscreen_var.get()
        self.cfg["turn_screen_off"] = self.turn_off_screen_var.get()
        self.cfg["stay_awake"] = self.stay_awake_var.get()
        self.cfg["video_bitrate"] = self.bitrate_combo.get().split(" ")[0]
        self.cfg["max_fps"] = self.fps_combo.get().split(" ")[0]
        self.cfg["video_buffer"] = self.buf_combo.get().split(" ")[0]
        self.cfg["audio"] = self.audio_var.get()
        save_config(self.cfg)

    def _refresh_devices_thread(self):
        threading.Thread(target=self._get_adb_devices, daemon=True).start()

    def _get_adb_devices(self):
        self.device_status_lbl.configure(text="● Checking devices...", text_color="#FFA500")
        try:
            res = subprocess.run([ADB_EXE, "devices", "-l"], capture_output=True, text=True, timeout=5)
            lines = res.stdout.strip().splitlines()
            devices = []
            for line in lines[1:]:
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "device":
                    dev_id = parts[0]
                    model = "Android Device"
                    for p in parts[2:]:
                        if p.startswith("model:"):
                            model = p.split(":")[1]
                    devices.append(f"{dev_id} ({model})")

            if devices:
                self.device_combo.configure(values=devices)
                self.device_combo.set(devices[0])
                self.device_status_lbl.configure(text=f"● Connected ({len(devices)})", text_color="#2ECC71")
            else:
                self.device_combo.configure(values=["No devices found"])
                self.device_combo.set("No devices found")
                self.device_status_lbl.configure(text="● No device detected", text_color="#E74C3C")
        except Exception:
            self.device_status_lbl.configure(text="● ADB Error", text_color="#E74C3C")

    def _enable_wireless_thread(self):
        threading.Thread(target=self._enable_wireless, daemon=True).start()

    def _enable_wireless(self):
        serial = self.get_selected_device_serial()
        if not serial:
            messagebox.showwarning("No Device", "Please plug your phone via USB first to configure wireless mode.")
            return

        if ":" in serial:
            messagebox.showinfo("Already Wireless", f"Device is already connected wirelessly via {serial}!")
            return

        self.status_bar.configure(text="Configuring Wireless ADB...")
        try:
            # 1. Get phone IP from WiFi interface
            res = subprocess.run([ADB_EXE, "-s", serial, "shell", "ip route"], capture_output=True, text=True, timeout=5)
            ip = None
            for line in res.stdout.splitlines():
                if "src" in line and not line.startswith("10.") and not "ccmni" in line:
                    parts = line.split()
                    if "src" in parts:
                        ip = parts[parts.index("src") + 1]
                        break

            if not ip:
                # Try fallback lookup
                res_ip = subprocess.run([ADB_EXE, "-s", serial, "shell", "getprop dhcp.wlan0.ipaddress"], capture_output=True, text=True, timeout=4)
                ip = res_ip.stdout.strip()

            if not ip:
                messagebox.showerror(
                    "Wi-Fi Not Detected", 
                    "Could not detect a local Wi-Fi IP address on your phone.\n\nPlease make sure your phone and PC are connected to the SAME Wi-Fi network!"
                )
                self.status_bar.configure(text="Wi-Fi setup failed")
                return

            # 2. Switch adb to tcpip port 5555
            subprocess.run([ADB_EXE, "-s", serial, "tcpip", "5555"], timeout=5)
            time.sleep(1)

            # 3. Connect to IP
            conn_res = subprocess.run([ADB_EXE, "connect", f"{ip}:5555"], capture_output=True, text=True, timeout=6)
            if "connected" in conn_res.stdout.lower():
                messagebox.showinfo(
                    "Wireless Connected!", 
                    f"Success! Connected to phone at {ip}:5555.\n\nYou can now UNPLUG your USB cable!"
                )
                self._get_adb_devices()
            else:
                messagebox.showerror("Connection Failed", f"Output from adb connect: {conn_res.stdout}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to enable wireless mode: {e}")
        finally:
            self.status_bar.configure(text="Ready to launch")

    def get_selected_device_serial(self):
        sel_dev = self.device_combo.get()
        if sel_dev and not sel_dev.startswith("No devices"):
            return sel_dev.split()[0]
        return None

    def _reset_wm(self, serial=None):
        cmd_pfx = [ADB_EXE]
        if serial:
            cmd_pfx.extend(["-s", serial])
        try:
            subprocess.run(cmd_pfx + ["shell", "wm", "size", "reset"], timeout=4)
            subprocess.run(cmd_pfx + ["shell", "wm", "density", "reset"], timeout=4)
        except Exception:
            pass

    def build_engine_command(self):
        args = [ENGINE_EXE]

        dev_serial = self.get_selected_device_serial()
        if dev_serial:
            args.extend(["-s", dev_serial])

        disp_mode = self.cfg.get("display_mode", "phone_desktop_scaled")

        if disp_mode == "new_display":
            args.append("--new-display=1920x1080/200")
        elif disp_mode == "phone_desktop_scaled":
            # Set physical display to widescreen landscape so real phone UI renders in desktop mode
            cmd_pfx = [ADB_EXE]
            if dev_serial:
                cmd_pfx.extend(["-s", dev_serial])
            try:
                subprocess.run(cmd_pfx + ["shell", "wm", "size", "1920x1080"], timeout=4)
                subprocess.run(cmd_pfx + ["shell", "wm", "density", "200"], timeout=4)
            except Exception:
                pass
            # Crop out the top status bar / camera notch strip so browser tabs touch the top border directly
            args.append("--crop=1920:997:0:83")

        # Native shortcuts & smooth cursor
        # Use sdk keyboard so Windows (Super/Meta) key does NOT close or throw you out of apps
        args.append("--keyboard=sdk")
        args.append("--mouse=sdk")
        # Ensure right click is Back, middle click is Home, and disable Windows key shortcut triggers
        args.append("--mouse-bind=bhsn:++++")
        args.append("--shortcut-mod=lalt,ralt")

        if self.cfg.get("turn_screen_off"):
            args.append("--turn-screen-off")
        if self.cfg.get("stay_awake"):
            args.append("--stay-awake")
        if self.cfg.get("fullscreen"):
            args.append("--fullscreen")

        args.append(f"--video-bit-rate={self.cfg.get('video_bitrate', '16M')}")
        args.append(f"--max-fps={self.cfg.get('max_fps', '60')}")
        
        video_buf = self.cfg.get("video_buffer", "0")
        args.append(f"--video-buffer={video_buf}")

        if not self.cfg.get("audio"):
            args.append("--no-audio")

        args.append("--window-title=mirror7")
        return args

    def toggle_session(self):
        serial = self.get_selected_device_serial()
        if self.engine_process and self.engine_process.poll() is None:
            self.engine_process.terminate()
            self.engine_process = None
            self._reset_wm(serial)
            self.btn_launch.configure(text="🚀 START DESKTOP", fg_color="#1f538d")
            self.status_bar.configure(text="Session stopped (Phone screen reset)")
            return

        sel_dev = self.device_combo.get()
        if not sel_dev or sel_dev.startswith("No devices"):
            messagebox.showwarning(
                "No Device Connected", 
                "Please connect your Android phone via USB (with USB Debugging turned ON in Developer Options), then click 'Refresh Devices'."
            )
            return

        cmd = self.build_engine_command()
        self.status_bar.configure(text="Launching Desktop...")

        def run_engine():
            try:
                env = os.environ.copy()
                env["SCRCPY_SERVER_PATH"] = ENGINE_SERVER
                env["ADB"] = ADB_EXE
                self.engine_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    env=env
                )
                self.btn_launch.configure(text="⏹ STOP SESSION", fg_color="#c0392b")
                self.status_bar.configure(text="● Active Desktop Session")

                for line in iter(self.engine_process.stdout.readline, ""):
                    print(line, end="")

                self.engine_process.wait()
            except Exception as e:
                print(f"Error launching: {e}")
            finally:
                self._reset_wm(serial)
                self.btn_launch.configure(text="🚀 START DESKTOP", fg_color="#1f538d")
                self.status_bar.configure(text="Ready to launch")
                self.engine_process = None

        threading.Thread(target=run_engine, daemon=True).start()

if __name__ == "__main__":
    app = Mirror7App()
    app.mainloop()
