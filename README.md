```text
  ╔═════════════╗
  ║  ═══════╗   ║
  ║        ╱    ║
  ║       ╱     ║
  ║      ╱      ║
  ╚═════════════╝
    m i r r o r 7
```

# mirror7

Turn your Android phone into a fast, widescreen desktop workspace on your Windows PC — over USB or Wi-Fi.

---

## What It Can Do

- **16:9 Widescreen Desktop Mode**: Scales your phone screen to `1920x1080` and crops out the top camera notch strip so browsers and apps fill the screen edge-to-edge. Automatically restores your phone's normal portrait screen when you stop the session.
- **Wireless Mode (Wi-Fi)**: Pair once over USB, unplug the cable, and run everything wirelessly over your local Wi-Fi.
- **Desktop Keyboard & Mouse**:
  - Zero-latency PC cursor that moves freely between your PC and phone window.
  - `Ctrl+C` (Copy), `Ctrl+V` (Paste), `Ctrl+A` (Select All), `Ctrl+F` (Find in Page), `Alt+Tab` (App Switcher).
  - **Right-Click** = Back | **Middle-Click** = Home | **Drag down from top** = Notification & Quick Settings shade (`Alt+N` / `Alt+Shift+N`).
  - Double-click / hold then drag, or `Shift + Click`, to select lines and paragraphs.
- **Performance & Battery Saving**: Configurable bitrate (`8M`–`32M`), frame rate (`30`–`120 fps`), zero-latency video buffer, PC audio forwarding, and automatic physical phone screen-off while mirroring.

---

## Setup Instructions

### 1. Prerequisites
- **Windows PC** with **Python 3** installed.
- Install the UI dependencies (one-time):
  ```bash
  pip install customtkinter pillow pywin32
  ```
- **Android Phone** with **USB Debugging** enabled:
  1. Open **Settings → About Phone** and tap **Build Number** 7 times to unlock Developer Options.
  2. Open **Settings → Developer Options** and turn on **USB Debugging**.

### 2. Launch mirror7
1. Connect your phone to your PC via USB (tap **Allow** on the USB debugging prompt on your phone).
2. Double-click `run.bat` (or run `python app.py`).
3. Click **🚀 START DESKTOP**.

### 3. Go Wireless (Optional)
1. Connect your phone and PC to the **same Wi-Fi network**.
2. With USB plugged in, click **📶 Enable Wireless Mode**.
3. Once it says connected, unplug your USB cable and click **🚀 START DESKTOP**.
> **Note:** Wireless mode may lag significantly unless you have a very fast Wi-Fi connection. For the smoothest zero-latency experience, use USB mode.

### Troubleshooting
- **Unplugged the USB cable before clicking Stop?** Plug the cable back in for a moment and double-click `reset_phone_screen.bat` to restore your phone's portrait screen immediately.

---

## About the Dev

Built by **[@caeseapia](https://x.com/caeseapia)** on X.  
If **mirror7** helped you out, feel free to buy me a coffee ☕:

- **Solana (`SOL`):** `6FFCKaNdgsqZtusYaXAvBB2gv3cQg95WUHvpZ7dgvYQA`
- **Ethereum (`ETH`):** `0x2ad663d19Fe91cDf38B32903D05D8ed0C0b7FB98`
