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
    macOS color picker addon for kshell.
</p>
<p align="center">
    <img src="https://img.shields.io/badge/python-3.12+-blue?style=flat-square" alt="Python">
    <img src="https://img.shields.io/badge/platform-macOS-lightgrey?style=flat-square" alt="Platform">
</p>

⠀

## What is kpick?

`kpick` is a native macOS color picker embedded directly into your `kshell` dashboard. It summons the system-level magnifying glass to sample any pixel on your screen and instantly converts it into multiple design-ready formats.

### Core Features
* **Native Sampler**: Calls the system-level `NSColorSampler` magnifying glass directly via PyObjC.
* **Auto Conversions**: Instantly generates HEX, RGB, HSL, and CMYK formats for the sampled color.
* **Clipboard Ready**: Features one-click copy buttons for any generated format.

⠀

## Screenshots section

<img src="kpick.png" alt="Screenshot" width="600">

⠀

## How to Use (For Users)

1. Make sure you have the **kshell** plugin installed and enabled in `ktools` first, as `kpick` mounts directly into its interface.
2. Download the `kpick` `.zip` archive from the Releases page.
3. Open the **ktools Plugin Manager** from your menu bar and click **import plugins** to install it.
4. Hit `Cmd + Space` to open `kshell` and navigate to the `kpick` tab. 
5. Click the "native sampler" button. The shell will hide itself and bring up the macOS magnifying glass. Click anywhere on your screen to sample a color, and the results will populate instantly.

⠀

by kriaiss.
