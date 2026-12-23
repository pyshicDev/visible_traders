#!/usr/bin/env python3
"""Move this template to another Horizon build.

    python3 tools/update_pin.py            the current Nightly's build
    python3 tools/update_pin.py <commit>   a build with an sdk-<commit> release
    python3 tools/update_pin.py --check    the pins agree with the fetched SDK (after `cargo horizon-mod check`)

The game version, Horizon commit and mixins revision in horizon-mod.toml come from that build's sdk.json, and the
README's mentions follow. Nothing is written unless every one of them could be moved. `cargo horizon-mod check` then
fetches the SDK itself and verifies its signature.
"""
import json
import pathlib
import re
import sys
import tomllib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RELEASES = "https://github.com/horizon-rust/horizon/releases/download"
PINS = ("game", "horizon", "mixins")
# The values reach files, a branch name and commands people copy, and this copy of sdk.json isn't verified yet.
FORMS = {
    "game": r"[0-9][0-9A-Za-z.-]*",
    "horizon": r"[0-9a-f]{40}",
    "mixins": r"[0-9a-f]{40}",
    "rust": r"[0-9]+\.[0-9]+\.[0-9]+",
    "date": r"[0-9]{4}-[0-9]{2}-[0-9]{2}",
}


class Refused(Exception):
    """Why nothing was moved."""


def read_sdk(sdk):
    """The checked values this template takes from an sdk.json."""
    try:
        found = {
            "game": sdk["build"]["game"],
            "horizon": sdk["build"]["commit"],
            "mixins": sdk["mixins"]["rev"],
            "rust": sdk["toolchain"]["rust"],
            "date": sdk["build"]["date"],
        }
    except (KeyError, TypeError) as error:
        raise Refused(f"sdk.json: no {error}") from None
    for key, form in FORMS.items():
        if not isinstance(found[key], str) or not re.fullmatch(form, found[key]):
            raise Refused(f"sdk.json: unexpected {key} {found[key]!r}")
    return found


def move_manifest(text, new):
    """horizon-mod.toml with the three [native] pins moved, keeping its comments and spacing."""
    before = tomllib.loads(text)
    # The [native] table's own lines, up to the next table.
    table = re.search(r"^[ \t]*\[[ \t]*native[ \t]*\][^\n]*\n(?:(?![ \t]*\[)[^\n]*(?:\n|\Z))*", text, re.M)
    if not table:
        raise Refused("horizon-mod.toml: no [native] table")
    lines = table[0]
    for key in PINS:
        lines = re.sub(rf"""^([ \t]*{key}[ \t]*=[ \t]*)(?:"[^"\n]*"|'[^'\n]*')""", rf'\g<1>"{new[key]}"', lines, flags=re.M)
    moved = text[: table.start()] + lines + text[table.end() :]
    # The whole result, not the edits: every pin moved and nothing else changed.
    wanted = {**before, "native": {**before["native"], **{key: new[key] for key in PINS}}}
    try:
        after = tomllib.loads(moved)
    except tomllib.TOMLDecodeError as error:
        raise Refused(f"horizon-mod.toml: {error}") from None
    if after != wanted:
        raise Refused("horizon-mod.toml: can't move game, horizon and mixins in [native] as written; move them by hand")
    return moved


def move_readme(text, new):
    """README.md with every mention of the pinned build moved, whichever build each names now."""
    line = (f"> **Pinned Horizon build:** `{new['horizon'][:7]}`, Minecraft {new['game']}, {new['date']} "
            f"([SDK release](https://github.com/horizon-rust/horizon/releases/tag/sdk-{new['horizon']})).")
    for mention, moved in (
        (r"^> \*\*Pinned Horizon build:\*\*.*$", line),
        (r"(?<=--rev )[0-9a-f]{40}(?= cargo-horizon-mod$)", new["horizon"]),
        (r'(?<=sdk = ")[0-9a-f]{40}(?="$)', new["horizon"]),
        (r"(?<=rustup toolchain install )[0-9.]+(?= )", new["rust"]),
    ):
        text, found = re.subn(mention, moved, text, flags=re.M)
        if found != 1:
            raise Refused(f"README.md: {found} places match {mention}, not one")
    return text


def replace(path, text):
    """Writes the whole file or, when that fails, leaves the old one."""
    new = path.with_name(path.name + ".new")
    new.write_text(text)
    new.replace(path)


def main(argument):
    manifest, readme = ROOT / "horizon-mod.toml", ROOT / "README.md"
    text, readme_text = manifest.read_text(), readme.read_text()
    native = tomllib.loads(text)["native"]
    old = {key: native[key] for key in PINS}

    if argument == "--check":
        sdk = read_sdk(json.loads((ROOT / ".horizon/sdk/sdk.json").read_text()))
        fix = f"run python3 tools/update_pin.py {sdk['horizon']}"
        if old != {key: sdk[key] for key in PINS}:
            raise Refused(f"horizon-mod.toml pins {old}, its SDK has {sdk}: {fix}")
        if move_readme(readme_text, sdk) != readme_text:
            raise Refused(f"README.md names another build than the pinned one: {fix}")
        return

    if argument and not re.fullmatch(FORMS["horizon"], argument):
        raise Refused("write the build's full commit (40 hex digits)")
    release = f"sdk-{argument}" if argument else "nightly"
    with urllib.request.urlopen(f"{RELEASES}/{release}/sdk.json", timeout=60) as response:
        new = read_sdk(json.load(response))
    if argument and new["horizon"] != argument:
        raise Refused(f"{release} holds the SDK of {new['horizon']}")
    # Both results first, so a refusal leaves both files as they were. After a failed write the same command finishes the move.
    moved, moved_readme = move_manifest(text, new), move_readme(readme_text, new)
    replace(manifest, moved)
    replace(readme, moved_readme)
    print(f"{old['horizon'][:7]} ({old['game']}) -> {new['horizon'][:7]} ({new['game']})")


if __name__ == "__main__":
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else None)
    except Refused as refused:
        sys.exit(str(refused))
