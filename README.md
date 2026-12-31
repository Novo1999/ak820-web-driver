# AK820 web driver

Backlight control for the wired AJAZZ AK820 V1 (USB `1a2c:9605`) in Chrome, Edge or another Chromium browser.

## Set up on Linux (once)

Linux keeps keyboards closed to normal users, so add the permission rule:

```bash
sudo cp 60-ak820.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
```

Then unplug the keyboard and plug it back in.

The rule lets programs running as you open the keyboard's second USB interface. That interface
also carries media keys and some extra key reports. To undo it, delete
`/etc/udev/rules.d/60-ak820.rules` and replug.

## Use

```bash
./start.sh
```

Press **Connect keyboard** and pick "USB Gaming Keyboard". Chrome remembers the choice.

## Use it online

https://novo1999.github.io/ak820-web-driver/ works in Chrome or Edge on any computer. Linux needs the
permission rule below. The online page does not share its look with the helper described further down.

## Terminal command

```bash
ln -s ~/Desktop/ak820-web-driver/ak820 ~/.local/bin/ak820
```

```bash
ak820 wave --brightness 2 --speed 3   # any effect; ak820 --help lists them
ak820 off
ak820 on
ak820 brightness 3
ak820 status
```

## Automatic lighting

A background helper turns the light off while the screen is locked (Cinnamon) and dims it at night.

```bash
cp ak820.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now ak820
```

```bash
ak820 night 22:00 07:00 --brightness 1   # change the hours or level
ak820 night off
ak820 lock off                           # keep the light on while locked
journalctl --user -u ak820               # what the helper did
```

At night, a brightness change lasts until morning. Changes made with Fn keys are invisible to the
helper, so the next lock or night change goes back to the last look set on the page or in the terminal.

To remove it: `systemctl --user disable --now ak820`, then delete
`~/.config/systemd/user/ak820.service` and `~/.local/bin/ak820`.

Settings are in `~/.config/ak820/ak820.json`. Run the tests with `python3 test_ak820.py`.

## Protocol

Feature report 7 on usage page `0xFF01`, seven data bytes:

```
FF FF <mode - 1> <brightness 1-4, 0 = off> <speed - 1> 00 00
```

Reading report 7 returns the firmware version. The keyboard cannot report its current lighting.
Key remapping, macros and per-key lighting are not included: no protocol for them is known on this board.

Protocol and mode names come from [garrythedude/AK820](https://github.com/garrythedude/AK820) (MIT).
Not affiliated with AJAZZ.
