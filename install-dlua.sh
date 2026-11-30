#!/usr/bin/env bash
# Standalone installer for the published Arch/CachyOS build of dLua.
set -euo pipefail

readonly repository='https://github.com/Ukognoz/dLua.git'
readonly release='v0.1.0-5'
readonly revision='6d6dc5f187d07ee62efdc6a78c72fedf7cd60c09'

if [[ ${1:-} == --help || ${1:-} == -h ]]; then
    cat <<'HELP'
dLua installer for Arch Linux and CachyOS — version 0.1.0, package revision 5
Usage: bash install-dlua.sh

Installs git and base-devel with pacman, downloads the published Git revision,
then runs makepkg -si to build dLua and install its dependencies and package.
Run as your normal user; sudo is requested only by package management.
Your scripts and settings are preserved. Discord integration remains opt-in.
An existing Discord client is needed; this installer does not install Discord.
HELP
    exit 0
fi
if (( $# != 0 )); then
    echo 'Unknown argument. Use --help.' >&2
    exit 2
fi
if (( EUID == 0 )); then
    echo 'Run this script as your normal user, without sudo. makepkg cannot run as root.' >&2
    exit 1
fi
for command in pacman sudo; do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "Missing $command. This installer requires Arch Linux or CachyOS with sudo." >&2
        exit 1
    fi
done

echo "Installing dLua 0.1.0 (package revision 5) from $repository"
echo 'Account-risk notice: https://github.com/Ukognoz/dLua/blob/main/disclaimer.md'
if [[ -e "$HOME/.local/bin/dlua" || -L "$HOME/.local/bin/dlua" ]]; then
    echo 'Existing local installation detected. It will not be overwritten.'
    echo 'Disable its Discord start integration before switching installations.'
    echo 'After installation, use /usr/bin/dlua gui and follow the migration notes:'
    echo 'https://github.com/Ukognoz/dLua#installation-cachyos'
fi

# Keep normal pacman prompts. Do not refresh package databases without an upgrade.
sudo pacman -S --needed git base-devel

build_parent="${XDG_CACHE_HOME:-$HOME/.cache}/dlua-installer"
mkdir -p -- "$build_parent"
build_directory=$(mktemp -d "$build_parent/build.XXXXXXXX")
cleanup() {
    result=$?
    if (( result == 0 )); then
        rm -rf -- "$build_directory"
    else
        printf 'Installation stopped. Build files kept at: %s\n' "$build_directory" >&2
    fi
}
trap cleanup EXIT

git clone --depth 1 --branch "$release" -- "$repository" "$build_directory/source"
cd -- "$build_directory/source"
if [[ $(git rev-parse HEAD) != "$revision" ]]; then
    echo 'The release tag no longer matches the expected Git revision. Installation stopped.' >&2
    exit 1
fi

# Dependency installation, source checksums, tests and package installation.
makepkg -si

echo
echo 'dLua installed. Open dLua Studio in the application menu or run:'
echo '  /usr/bin/dlua gui'
echo 'For future dLua versions, download and run the installer from the new release.'
echo 'The Pacman hook reloads selected scripts; it does not download dLua updates.'
