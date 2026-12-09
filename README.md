# LENLU Tools Installer

A stylish Python terminal installer for Kali Linux and Parrot OS tool packs. It uses Rich to render a clean catalog, writes install plans and logs into the `lenlu_tools` workspace, and can preview or run package installs from a menu-driven interface.

## What it does

- Creates and uses its own workspace under `lenlu_tools`
- Saves install plans in `lenlu_tools\plans`
- Stores logs in `lenlu_tools\logs`
- Caches discovered package data in `lenlu_tools\manifests`
- Shows Kali quick packs, Kali category packs, and Parrot tool packs in a styled terminal catalog
- Supports `--list-only`, `--dry-run`, `--all`, `--kali`, `--parrot`, `--custom`, and `--export`
- Uses a native Linux shell or WSL when available, otherwise falls back to preview mode

## How to run

```bash
pip install -r requirements.txt
python lenlu_tools_installer.py
```

## Useful modes

```bash
python lenlu_tools_installer.py --list-only
python lenlu_tools_installer.py --dry-run
python lenlu_tools_installer.py --all
python lenlu_tools_installer.py --kali
python lenlu_tools_installer.py --parrot
```

## Notes

- `Install all available tool packs` combines the Kali metapackages from the catalog with any Parrot `parrot-tools*` packages discovered from the apt index.
- For real installation, run the tool inside Kali, Parrot, or a WSL distro with `apt` access.
- If no apt-capable shell is available, the tool saves a JSON plan and prints the exact command to run manually.

---

<p>
  <a href="https://lenlu-groups-digital-products.lenlu-arun-9783.chatgpt.site/projects/tool1/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="brand/lenlu-groups-lockup-mono.svg">
      <img src="brand/lenlu-groups-lockup.svg" width="160" height="56" alt="">
    </picture><br>
    A digital product by Lenlu Groups
  </a>
</p>
