"""Verify or refresh the generated ForeverCore files after overlaying the macro grid."""
import argparse
import json
import re
from pathlib import Path

from tools.forever_tools import embed


def refresh(root: Path, write: bool) -> None:
    toc = root / "MacroAssistForever.toc"
    loads = embed._loads(toc.read_text(encoding="utf-8-sig"))
    begin, end = loads.index(embed.HOST_BEGIN), loads.index(embed.HOST_RUN)
    if end <= begin:
        raise ValueError("The host runner must follow the addon files")
    wrapped = embed._lua_graph(root, loads[begin + 1 : end])
    for name in wrapped:
        source = (root / name).read_bytes().removeprefix(embed.BOM).replace(b"\r\n", b"\n")
        if not (source.startswith(embed.HEADER) and source.endswith(embed.FOOTER)):
            raise ValueError(f"{name} must be wrapped with the ForeverCore host")
    runner = root / embed.HOST_RUN
    manifest = root / embed.PREFIX / "bundle.json"
    metadata = json.loads(manifest.read_text(encoding="utf-8"))
    metadata["wrapped"] = wrapped
    previous_runner = runner.read_bytes().replace(b"\r\n", b"\n")
    marker = re.sub(rb"(?m)^if #chunks ~= \d+ then$", b"if #chunks ~= __WRAPPED__ then", previous_runner)
    if marker != embed.RUN_SOURCE:
        raise ValueError("The installed host runner uses a different ForeverCore generator")
    outputs = {
        runner: embed.RUN_SOURCE.replace(b"__WRAPPED__", str(len(wrapped)).encode("ascii")),
        manifest: (json.dumps(metadata, indent=2, sort_keys=True) + "\n").encode("utf-8"),
    }
    for path, data in outputs.items():
        if b"\r\n" in path.read_bytes():
            outputs[path] = data.replace(b"\n", b"\r\n")
    mismatches = [path for path, data in outputs.items() if path.read_bytes() != data]
    if mismatches and not write:
        raise ValueError("Stale generated files: " + ", ".join(str(path.relative_to(root)) for path in mismatches))
    for path in mismatches:
        path.write_bytes(outputs[path])
    print(f"Verified {len(wrapped)} packaged Macro Assist Forever files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("addon", type=Path, help="staged MacroAssistForever package")
    parser.add_argument("--write", action="store_true", help="regenerate the runner and manifest in the staged copy")
    options = parser.parse_args()
    try:
        refresh(options.addon, options.write)
    except (OSError, ValueError, embed.EmbedError) as error:
        parser.exit(1, f"{error}\n")
