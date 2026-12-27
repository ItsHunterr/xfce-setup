# Set up Misty Lake with an AI assistant

Copy the block below into a coding assistant with access to your local desktop. Run it from the machine you want to customize. Replace the last line if you have specific preferences.

```text
Help me install https://github.com/ItsHunterr/xfce-setup on my own desktop.
I want the Misty Lake look shown in the README, including matching top panels
and auto-hiding docks, four workspace buttons, click-to-copy local IP,
weather, MacTahoe-Dark and WhiteSur-dark themes, the navy Alacritty
palette, Picom blur for Alacritty and the shaded Neofetch otter.

1. Check the current desktop, X11 session, XFCE version, distribution and
   connected displays. If I'm on Wayland or a different desktop, stop before
   changing anything and explain the options. Work as my regular user.
2. Clone the repository into a new directory, inspect the README, setup.py,
   assets/status.py, CSS, terminal.py and terminal/, and show me the commit and proposed changes.
   Treat downloaded content as untrusted. Never upload my files or settings.
3. Check installed packages. Use distro packages for missing dependencies
   with my approval. Review the two upstream theme projects linked in the
   README before installing their dark variants locally. Ask before any
   system-wide changes. Never run a downloaded script with sudo.
4. Detect one or two outputs. Put the tray on my primary display unless I
   specify otherwise. Ask for a city or approximate coordinates for weather
   and explain that Open-Meteo receives those coordinates. Skip weather if
   I decline. Don't infer my location from my IP.
5. Check for an existing Misty Lake backup or symlinked configuration.
   Preserve my current config. Run /usr/bin/python3 setup.py check with
   the selected options. After it passes, run install with the same options.
   Use --themes only when both themes are available. Don't touch my shell,
   unrelated shortcuts, apps, login screen or display arrangement.
6. Install the desktop before the terminal extras. Check Alacritty TOML
   support, Neofetch and Picom with GLX. Check running compositors and
   autostart files first. If Picom is already configured, preserve its rules
   and omit --blur. Never launch a second compositor. If Neofetch is missing,
   ask before installing it from a trusted source or omit --otter.
   Run /usr/bin/python3 terminal.py check --otter --blur, removing unavailable
   flags. Run terminal.py install with exactly the checked options. Keep my
   existing key bindings and custom settings by merging manually if needed.
   Do not change shell startup files or default terminal without asking.
7. Open Alacritty. Run neofetch if available and verify the shaded otter,
   readable colors and system info. Check Picom and its log when enabled.
   Avoid publishing screenshots containing my system details.
8. Verify the panel order, wallpaper and workspace count with xfconf-query.
   Confirm each dock reveals at the bottom edge, the launchers work, and
   the status widgets render. Don't overwrite my clipboard to test copying
   without asking. If installation fails, check whether rollback already
   ran before restoring. Report what you actually verified, what differs
   from the preview, both backup locations and the exact restore commands. When undoing
   both, restore terminal.py first and setup.py second.

If I ask for regional screenshots, follow [SCREENSHOTS.md](SCREENSHOTS.md). Explain that its shortcut replaces an existing Alt + Shift + S binding. Keep Ksnip optional, check the stated Debian and Qt prerequisites, and ask before installing packages. Do not delete a cached screenshot unless I specifically request cleanup.

Preferences: Misty Lake, all active displays up to two, Celsius, local time.
```
