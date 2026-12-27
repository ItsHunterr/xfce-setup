# Misty Lake · XFCE

A dark, quiet XFCE desktop for one or two screens. Four small workspace buttons sit beside the session menu. The dock stays out of sight until you reach the bottom edge.

![Misty Lake with Alacritty, the Neofetch otter and the dock](previews/desktop-terminal.png)

[Install with an AI assistant](AI-SETUP.md) · [Screenshot and clipboard setup](SCREENSHOTS.md) · [Desktop](#install) · [Terminal & otter](#terminal) · [Restore your desktop](#restore) · [Wallpapers](#wallpapers)

## A closer look

[View the clean desktop without the terminal](previews/desktop.png)

![Launcher and running windows](previews/dock.png)

The mountain opens the applications menu. The next four shortcuts launch your preferred terminal, browser, file manager and XFCE App Finder. Running windows appear separately with lavender dots, including windows from the other monitor.

![Weather, local address, audio, notifications and clipboard](previews/status.png)

- **Click the address** to copy the local IPv4 address without a trailing newline. Click the network icon for connection settings. Hover for CPU and RAM usage.
- **Click the speaker** for audio controls. The small red dot represents microphone activity.
- **Scroll over the squares** to switch workspaces. The clock uses your system time.
- **Reveal tray apps** with the arrow after grouping them. The first display hosts the system tray and Clipman.

Screenshots come from a temporary 1920 × 1080 XFCE session with a demo account label, sample IP, weather, system details and app windows. The dock is shown open. Your session menu displays your own username.

## Install

Designed for **XFCE 4.20 on X11**. Tested on Debian with a single virtual display. The two-display layout follows the original dual-monitor setup. This replaces the current panel layout, sets four workspaces, enables compositing, appends GTK 3 panel styles and changes the wallpaper. Save your work first. Your panels briefly disappear during installation.

### 1. Get the files

On Debian with XFCE already installed, install any missing dependencies:

```bash
sudo apt install git python3-dbus x11-xserver-utils iproute2 xclip curl \
  xfce4-genmon-plugin xfce4-pulseaudio-plugin xfce4-clipman-plugin \
  xfce4-notifyd xfce4-appfinder xfce4-taskmanager exo-utils nm-connection-editor
git clone https://github.com/ItsHunterr/xfce-setup.git
cd xfce-setup
```

Review [setup.py](setup.py), [the widgets](assets/status.py) and [panel styles](assets/panel.css). Run the installer as your regular desktop user in a terminal inside XFCE. It uses the system Python and your active session bus.

### 2. Choose the look

By default, the installer keeps your existing GTK, window and icon themes. For the screenshot look, install [MacTahoe GTK](https://github.com/vinceliuice/MacTahoe-gtk-theme) and [WhiteSur icons](https://github.com/vinceliuice/WhiteSur-icon-theme) from their authors first. The optional `--themes` flag selects **MacTahoe-Dark** and **WhiteSur-dark** from `~/.local/share` or `/usr/share`. Third-party themes are separate downloads.

### 3. Check and apply

For automatic display detection, Misty Lake and no weather requests:

```bash
/usr/bin/python3 setup.py check
/usr/bin/python3 setup.py install
```

For the full look, use this example **instead**. Replace the sample London coordinates with your own approximate latitude and longitude. Use `--weather=-33.9,151.2` for a negative latitude.

```bash
/usr/bin/python3 setup.py check --themes --weather 51.5,-0.1
/usr/bin/python3 setup.py install --themes --weather 51.5,-0.1
```

| Option | What it changes |
| --- | --- |
| `--outputs DP-1 HDMI-1` | Sets the tray display first. Use names from `xrandr --listactivemonitors`. Choose one or two outputs. |
| `--wallpaper amber-summit` | Selects another background on all four workspaces. |
| `--weather LAT,LON` | Enables Celsius readings from [Open-Meteo](https://open-meteo.com/). Coordinates go to the weather service. Successful readings are cached locally for 15 minutes. An asterisk marks a stale reading. |
| `--themes` | Applies the optional themes above. |

Once your tray apps are open, run this optional command to group them under the arrow. Repeat for newly installed apps.

```bash
/usr/bin/python3 setup.py group-tray
```

## Terminal

![Alacritty with the six-color shaded otter and a sample Neofetch readout](previews/terminal.png)

The [Alacritty theme](terminal/alacritty.toml) uses midnight navy, off-white text, a pale blue cursor and 11 pt monospace. The background is 92% opaque. The [otter](terminal/otter-shaded.txt) is colored Unicode text, so it works without an image viewer or graphics protocol.

The terminal installer works independently. If installing both parts, apply the desktop layout first. Run these commands from the repository as your desktop user. **The installer backs up and replaces your Alacritty TOML**, including any custom bindings. To keep a heavily customized config, merge the colors, window and font sections manually instead.

### Full terminal setup

Tested with Alacritty 0.15.1, Picom 12.5 and Neofetch on XFCE X11. Install Alacritty and Picom from your distribution first. The otter requires the original [Neofetch](https://github.com/dylanaraps/neofetch) command. Some distributions no longer ship it. Leave out `--otter` if it's unavailable.

```bash
/usr/bin/python3 terminal.py check --otter --blur
/usr/bin/python3 terminal.py install --otter --blur
```

Open a fresh Alacritty window and run `neofetch`. For the palette alone, omit both flags from both commands.

| Option | Behavior |
| --- | --- |
| `--otter` | Copies the shaded otter and appends [four settings](terminal/otter.conf) to your Neofetch config. Keeps your existing info fields. |
| `--blur` | Starts Picom now and at XFCE login. Replaces XFWM compositing for the session. The [GLX rules](terminal/picom.conf) limit dual-Kawase blur to Alacritty. Shadows and VSync apply desktop-wide. Firefox is excluded from shadows so no extra shadow outline appears around its window. |

Already running Picom? Omit `--blur` and review the blur rules for your own config. Never run two compositors together. If GLX is unavailable, keep the 92% opacity without blur. The [launcher](terminal/blur.py) re-enables XFWM compositing when Picom exits.

If a terminal appears blank under software-rendered GLX, try reloading only this Picom instance. The virtual preview display needed this step. If rendering still fails, restore and reinstall without `--blur`.

```bash
pkill -USR1 -u "$(id -u)" -f '^picom --config .*/misty-lake-terminal/picom[.]conf$'
```

For an otter on every interactive **zsh** startup, add this once to `~/.zshrc` if you want it. The installer leaves shell files and default applications alone.

```zsh
if [[ -o interactive && -t 1 ]] && command -v neofetch >/dev/null; then
  neofetch
fi
```

### Undo the terminal setup

```bash
/usr/bin/python3 terminal.py restore
```

This restores the saved files and stops only the Picom instance started by this installer. Private backups and the startup log live in `~/.config/misty-lake-terminal/` by default. Restore archives that directory with a timestamp. Remove the optional shell snippet manually if you added it.

## Restore

If you installed both components, restore the terminal first. The command below restores the desktop layout only.

From the cloned folder:

```bash
/usr/bin/python3 setup.py restore
```

The installer saves the previous panel settings, launcher files, GTK CSS and affected desktop settings under `~/.config/xfce4/misty-lake/backup` by default. Keep this directory private. Restore before reinstalling with different options. Restore also saves the replaced files under a timestamped `replaced-*` directory. Later edits to the active panel or GTK CSS will need to be reapplied.

If a plugin is missing, install its package and rerun `check`. If the installer detects a symlinked panel directory or GTK CSS file, manage those files through your dotfiles tool. If you use a different scale or font, adjust the clock padding in [panel.css](assets/panel.css) before installing. The translucent background uses XFCE compositing without blur.

## Wallpapers

Click a wallpaper for its original PNG. All three were generated for this setup.

| Misty Lake · default | Amber Summit | Neon Summit |
| --- | --- | --- |
| [![Deep blue lake](assets/misty-lake.png)](assets/misty-lake.png) | [![Orange sun and blue mountains](assets/amber-summit.png)](assets/amber-summit.png) | [![Coral sun and violet ridges](assets/neon-summit.png)](assets/neon-summit.png) |
| `misty-lake` | `amber-summit` | `neon-summit` |
