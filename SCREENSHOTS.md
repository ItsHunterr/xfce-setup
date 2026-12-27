# Screenshot setup on Debian with XFCE (X11)

Press **Alt + Shift + S**, drag over the area you want, then press **Ctrl + V** to paste. Press **Esc** to cancel.

To edit a capture, open Ksnip from the applications menu and paste the screenshot.

## Set up clipboard capture

XFCE Screenshooter and Clipman are already installed in the tested setup. Run these commands in an XFCE terminal to reproduce the settings. The first command replaces any existing binding for Alt + Shift + S.

~~~bash
xfconf-query -c xfce4-keyboard-shortcuts -p '/commands/custom/<Shift><Alt>s' \
  -n -t string -s '/usr/bin/xfce4-screenshooter -r -c -d 0'

xfconf-query -c xfce4-panel -p /plugins/clipman/settings/max-images-in-history \
  -n -t uint -s 0
~~~

The shortcut captures a region directly to the clipboard with no delay, editor window, or automatic file save. Clipman keeps text history and skips image history. This affects all copied images. Copies saved by other apps are separate.

On the original setup, the earlier Win + Shift + S binding was removed and Clipman's cached image at `~/.cache/xfce4/clipman/image0.png` was deleted. Neither step is needed on a fresh setup. The cached image deletion is only relevant when deliberately clearing an old saved screenshot.

## Optional Ksnip editor

Administrator access was unavailable on the original setup, so Ksnip was installed per user from Debian packages. The shortcut works independently of Ksnip. To reproduce the install on Debian 13 amd64 with the same Qt dependencies already present, run this in Bash on a fresh account.

~~~bash
(
  set -e
  cd "$(mktemp -d)"
  apt download ksnip libkcolorpicker-qt5-0 libkimageannotator-qt5-0
  base="$HOME/.local/opt/ksnip"
  exe="$HOME/.local/bin/ksnip"
  mkdir -p "$base" "$HOME/.local/bin" "$HOME/.local/share/applications"
  for package in ./*.deb; do
    dpkg-deb -x "$package" "$base"
  done
  cat > "$exe" <<'LAUNCHER'
#!/bin/sh
export LD_LIBRARY_PATH="$HOME/.local/opt/ksnip/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$HOME/.local/opt/ksnip/usr/bin/ksnip" "$@"
LAUNCHER
  chmod +x "$exe"
  icon="$base/usr/share/icons/hicolor/scalable/apps/ksnip.svg"
  sed -E "s|^Exec=(/usr/bin/)?ksnip|Exec=$exe|;s|^Icon=ksnip|Icon=$icon|" \
    "$base"/usr/share/applications/*.desktop > "$HOME/.local/share/applications/ksnip.desktop"
  "$exe" --version
)
~~~

APT does not automatically update this local installation.
