<div align="center">
    <pre>
    __             .__        __    
    |  | _________ |__| ____ |  | __
    |  |/ /____ \ \|  |/ ___\|  |/ /
    |    <|  |_> > |  \  \___|    < 
    |__|_ \   __/  |__|\___  >__|_ \
        \/|__|            \/     \/
    </pre>
</div>
<p align="center">
    Native macOS eyedropper and color format converter for kshell.
</p>
<p align="center">
    <img src="https://img.shields.io/badge/python-3.9+-blue?style=flat-square" alt="Python">
    <img src="https://img.shields.io/badge/platform-macOS-lightgrey?style=flat-square" alt="Platform">
    <img src="https://img.shields.io/badge/ktools-2.0.0+-brightgreen?style=flat-square" alt="ktools">
</p>

⠀

## What is kpick?
kpick is a `kshell` tab plugin providing a screen color eyedropper, manual palette picker, and instant HEX, RGB, HSL, and CMYK converter.

## Screenshots section

<div align="center">
<table>
  <tr>
    <td align="center"><b>Light Mode</b><br><img src="kpick_light.png" alt="Light Mode" width="420"></td>
    <td align="center"><b>Dark Mode</b><br><img src="kpick_dark.png" alt="Dark Mode" width="420"></td>
  </tr>
</table>
</div>

## Features
- **Screen Eyedropper:** Temporarily hides the shell while you sample any pixel on screen, then reopens with the captured color loaded.
- **Palette Picker:** Open a color palette dialog when you want to adjust or pick a color manually instead of sampling from screen.
- **4 Live Formats:** Displays a large circular swatch alongside ready-to-copy `HEX`, `RGB`, `HSL`, and `CMYK` strings.
- **One-Click Copy:** Clicking `copy` on any format copies the value to your clipboard and closes `kshell`.

## How to Use (For Users)
1. Install both `kshell` and `kshelladdon_kpick` into your ktools `plugins` directory and restart ktools.
2. Open `kshell` (`Alt + Space` by default) and switch to the `picker` tab.
3. Click `native sampler` to sample any pixel on your display, or click `palette` to choose a color manually.
4. Click `copy` next to the `HEX`, `RGB`, `HSL`, or `CMYK` row to copy it and dismiss the shell.

---

## For Developers

### 1. Architecture & Implementation
`kshelladdon_kpick` mounts `KPickTab(QWidget)` into `kshell` and delegates screen sampling to `AppKit.NSColorSampler`:

- **Tab Registration:** `Plugin.__init__` schedules `QTimer.singleShot(500, self.register)`, retrying every `500 ms` until `ktools.plugins["kshell"].shell` exists, then mounts `KPickTab` under `shell.register_tab("kpick", "picker", self.widget)`.
- **Native Sampler Flow (`NSColorSampler`):** Clicking `native sampler` calls `run_native_picker()`, hides the shell via `window().hide_anim()`, waits `250 ms`, and invokes `NSColorSampler.alloc().init().showSamplerWithSelectionHandler_(self.handle_native_color)`. When a color is selected, `handle_native_color(ns_color)` converts normalized RGBA channels (`redComponent()`, `greenComponent()`, `blueComponent()` scaled `0..255`) into `QColor(r, g, b)`, schedules `update_formats()` on the main thread (`QTimer.singleShot(0, ...)`), and restores the shell `100 ms` later via `window().ktools.toggle_plugin("kshell")`.
- **Palette & Format Cards:** `open_dialog()` calls `QColorDialog.getColor(options=QColorDialog.ColorDialogOption.DontUseNativeDialog)`. `update_formats(color)` updates the `90 x 90` px swatch (`#007AFF` default) and recreates four `ColorCard(QFrame)` widgets (`HEX`, `RGB`, `HSL` via `color.getHsl()`, and `CMYK` via `calculate_cmyk(color)`). Clicking `copy` writes `QApplication.clipboard().setText(color_code)` and hides `kshell`.
- **Theme Adaptation:** `KPickTab.update_display()` reads `AppleInterfaceStyle == "Dark"` via `AppKit.NSUserDefaults` and updates `#PickBtn`, `#CardCopyBtn`, and `#ColorCardLabel` styles.

### 2. Configuration, Dependencies & Hooks
- **Manifest (`inf.json`):**
  - `name`: `"kshelladdon kpick"`
  - `ktools_version`: `"2.0.0"`
  - `preserve`: `[]`
  - `dependencies`: `[]` (`AppKit.NSColorSampler` is provided by ktools core)
- **Config File:** None; no state is written to disk.
- **Plugin Hooks & Cleanup (`unload()`):** `get_actions()` returns `[]`. `update_theme()` forwards to `self.widget.update_display()`. `unload()` calls `kshell.shell.unregister_tab("kpick")`, deletes all child `ColorCard` widgets in `cards_layout`, schedules `deleteLater()` on `self.widget`, and resets `self.widget = None`.
