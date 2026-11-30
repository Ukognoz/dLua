# Maintainer: Ukognoz
pkgname=dlua
pkgver=0.1.0
pkgrel=5
pkgdesc='Lua scripting workspace and opt-in theme loader for Discord'
arch=('any')
url='https://github.com/Ukognoz/dLua'
license=('AGPL-3.0-only' 'MIT' 'BSD-3-Clause')
depends=('python>=3.10' 'python-websockets' 'python-gobject' 'gtk4>=4.12' 'libadwaita>=1.4'
         'desktop-file-utils' 'procps-ng' 'coreutils')
optdepends=('discord: Discord client'
            'vesktop: alternative Discord client'
            'legcord: alternative Discord client'
            'flatpak: launch a Flatpak Discord client'
            'xorg-xwayland: run X11 clients in a Wayland session')
conflicts=('dlua-git')
options=('!strip')
_fengari_ver=0.1.4
_commit=ebf86c36b784f85175b27b9e3ba74273f8a7eee9
source=("${pkgname}-${_commit}.tar.gz::${url}/archive/${_commit}.tar.gz"
        "https://registry.npmjs.org/fengari-web/-/fengari-web-${_fengari_ver}.tgz")
sha256sums=('d7904726d527b08675b4ea54e58585d978ef092292404833f3e38d59c32dd039'
            'ad9dc3038acf2e2ca0d25ceebcb1607aea4e21892b7bf2b529cf54426f205fdb')

check() {
  cd "$srcdir/dLua-$_commit"
  python -m unittest discover -s tests -v
  desktop-file-validate packaging/dlua-studio.desktop
  bash -n packaging/dlua-update-hook
}

package() {
  cd "$srcdir/dLua-$_commit"
  install -Dm755 dlua "$pkgdir/usr/lib/dlua/dlua"
  install -Dm755 dlua-gui "$pkgdir/usr/lib/dlua/dlua-gui"
  install -Dm644 dlua_config.py "$pkgdir/usr/lib/dlua/dlua_config.py"
  install -Dm644 dlua_i18n.py "$pkgdir/usr/lib/dlua/dlua_i18n.py"
  for language in de en pl ja fr; do
    install -Dm644 "locales/$language.json" "$pkgdir/usr/share/dlua/locales/$language.json"
  done
  install -d "$pkgdir/usr/bin"
  ln -s ../lib/dlua/dlua "$pkgdir/usr/bin/dlua"
  ln -s ../lib/dlua/dlua-gui "$pkgdir/usr/bin/dlua-gui"
  install -Dm644 marketplace.json "$pkgdir/usr/share/dlua/marketplace.json"
  install -Dm644 Nocturnev2.1.lua "$pkgdir/usr/share/dlua/Nocturnev2.1.lua"
  for theme in Aurora Ember Paperlight; do
    install -Dm644 "$theme.lua" "$pkgdir/usr/share/dlua/$theme.lua"
  done
  install -Dm644 "$srcdir/package/dist/fengari-web.js" "$pkgdir/usr/share/dlua/fengari-web.js"
  install -Dm644 packaging/dlua-studio.desktop "$pkgdir/usr/share/applications/dlua-studio.desktop"
  install -Dm644 packaging/95-dlua-reinitialize.hook "$pkgdir/usr/share/libalpm/hooks/95-dlua-reinitialize.hook"
  install -Dm755 packaging/dlua-update-hook "$pkgdir/usr/lib/dlua/dlua-update-hook"
  install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
  install -Dm644 disclaimer.md "$pkgdir/usr/share/doc/$pkgname/disclaimer.md"
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
  install -Dm644 "$srcdir/package/LICENSE" "$pkgdir/usr/share/licenses/$pkgname/fengari-web-LICENSE"
  install -Dm644 packaging/THIRD-PARTY-LICENSES "$pkgdir/usr/share/licenses/$pkgname/THIRD-PARTY-LICENSES"
}
