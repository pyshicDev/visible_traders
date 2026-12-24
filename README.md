# Visible Traders (Horizon)

Native Horizon mod for **Minecraft 26.4.1** (pinned to build `ee172b7b26ebc080a62d0914363e5e3c4de68c84`) that previews locked villager trades (levels 2–5) inside the normal trading screen with a darkened, non-clickable row style.

## Versions
| Mod version | Minecraft | Horizon build | Status |
| :--- | :--- | :--- | :--- |
| **0.2.0** | `26.4.1` | `ee172b7b26ebc080a62d0914363e5e3c4de68c84` (Stable) | Latest |
| **0.1.0** | `26.3` | `c666da0ce8ba97d5542e9d321d40f9df10455e29` (Nightly) | Legacy |

## Features
- Shows future locked offers (`Lv 2–5`) directly below unlocked offers.
- Preserves real item tooltips and NBT components (including enchanted books).
- **Independent per-villager rolls (MC 1.21-style):** each villager gets its own seed for levels 2–5, so breaking and replacing a workstation rerolls future trades too, and leveling one villager does not shift another villager's preview.
- Works in singleplayer (`server-thread`) and multiplayer/dedicated servers via custom payload (`visible_traders:merchant_previews`).

## Installation
Native `.hmod` packages contain Rust source code and are compiled locally by Horizon Launcher against the exact pinned SDK (`ee172b7` for `0.2.0`, `c666da0` for `0.1.0`).

1. Download `visible_traders-0.2.0.hmod` (or `visible_traders-0.1.0.hmod` for MC 26.3) from the **Releases** page.
2. Place it in `<instance>/horizon-native-mods/` (for multiplayer, install it on the server and on every player's client, all on the same Horizon build).
3. Enable and build it from the launcher (or extract it to a folder and run `horizon-launcher native-build <folder> --instance "<Name>" --trust-native-code`).

## Credits
Inspired by [Visible Traders](https://modrinth.com/mod/visible-traders) by Ramixin (MIT).
