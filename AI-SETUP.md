# Set up Misty Lake with an AI assistant

Copy the block below into a coding assistant with access to your local desktop. Run it from the machine you want to customize. Replace the last line if you have specific preferences.

```text
Help me install https://github.com/ItsHunterr/xfce-setup on my own desktop.
I want the Misty Lake look shown in the README, including matching top panels
and auto-hiding docks, four workspace buttons, click-to-copy local IP,
weather, and the optional MacTahoe-Dark and WhiteSur-dark themes.

1. Check the current desktop, X11 session, XFCE version, distribution and
   connected displays. If I'm on Wayland or a different desktop, stop before
   changing anything and explain the options. Work as my regular user.
2. Clone the repository into a new directory, inspect the README, setup.py,
   assets/status.py and CSS, and show me the commit and proposed changes.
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
6. Verify the panel order, wallpaper and workspace count with xfconf-query.
   Confirm each dock reveals at the bottom edge, the launchers work, and
   the status widgets render. Don't overwrite my clipboard to test copying
   without asking. If installation fails, check whether rollback already
   ran before restoring. Report what you actually verified, what differs
   from the preview, the backup location and exact restore command.

Preferences: Misty Lake, all active displays up to two, Celsius, local time.
```
