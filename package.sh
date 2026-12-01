#!/bin/sh
# Rebuild the Linux release from the locked development environment.
set -eu
cd -- "$(dirname -- "$0")"

if [ "$(uname -s)" != Linux ] || [ "$(uname -m)" != x86_64 ]; then
    echo "This script builds Linux x86_64. Build other targets on that platform." >&2
    exit 1
fi

uv sync --locked
export PYINSTALLER_CONFIG_DIR="$PWD/build/pyinstaller-cache"
uv run --locked pyinstaller --noconfirm --clean pacman.spec
cp config.json play.sh PLAYING.txt .itch.toml dist/pacman/
chmod +x dist/pacman/play.sh dist/pacman/pacman

# Python's ZIP writer preserves file mode metadata and replaces old archives.
# Archive contents start at the root so itch can find .itch.toml immediately.
uv run --locked python - <<'PY'
from importlib.metadata import version
from pathlib import Path
import platform
import shutil

release = Path("dist/pacman")
build_info = (
    f"Platform: {platform.system()} {platform.machine()}\n"
    f"Build libc: {' '.join(platform.libc_ver())}\n"
    f"Python: {platform.python_version()}\n"
    f"PyInstaller: {version('pyinstaller')}\n"
    "Rebuild from the repository: ./package.sh\n"
    "Other Linux distributions and the itch app require separate testing.\n"
)
(release / "BUILD_INFO.txt").write_text(build_info, encoding="utf-8")
archive = shutil.make_archive(
    "dist/pacman-linux-x86_64", "zip", root_dir=release
)
print(f"Upload this file to itch.io: {archive}")
PY
