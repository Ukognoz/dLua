# Maintainer: Ukognoz
pkgname=dlua
pkgver=0.1.0
pkgrel=1
pkgdesc='Lua scripting workspace and opt-in theme loader for Discord'
arch=('any')
url='https://github.com/Ukognoz/dLua'
license=('AGPL-3.0-only' 'MIT' 'BSD-3-Clause')
depends=('python>=3.10' 'python-websockets' 'python-gobject' 'gtk4>=4.12' 'libadwaita>=1.4'
         'desktop-file-utils' 'procps-ng' 'coreutils')
optdepends=('discord: Discord client'
            'vesktop: alternative Discord client'
            'legcord: alternative Discord client'
            'flatpak: launch a Flatpak Discord client')
conflicts=('dlua-git')
options=('!strip')
_fengari_ver=0.1.4
source=("${pkgname}-${pkgver}.tar.gz::${url}/archive/refs/tags/v${pkgver}.tar.gz"
        "https://registry.npmjs.org/fengari-web/-/fengari-web-${_fengari_ver}.tgz")
sha256sums=('722bc28cf889cff5f211473bc5f3518889f37034998e30e96f4858cb537357e1'
            'ad9dc3038acf2e2ca0d25ceebcb1607aea4e21892b7bf2b529cf54426f205fdb')

check() {
  cd "$srcdir/dLua-$pkgver"
  python -m unittest discover -s tests -v
  desktop-file-validate packaging/dlua-studio.desktop
  bash -n packaging/dlua-update-hook
}

package() {
  cd "$srcdir/dLua-$pkgver"
  install -Dm755 dlua "$pkgdir/usr/lib/dlua/dlua"
  install -Dm755 dlua-gui "$pkgdir/usr/lib/dlua/dlua-gui"
  install -Dm644 dlua_config.py "$pkgdir/usr/lib/dlua/dlua_config.py"
  install -d "$pkgdir/usr/bin"
  ln -s ../lib/dlua/dlua "$pkgdir/usr/bin/dlua"
  ln -s ../lib/dlua/dlua-gui "$pkgdir/usr/bin/dlua-gui"
  install -Dm644 marketplace.json "$pkgdir/usr/share/dlua/marketplace.json"
  install -Dm644 discord_clean.lua "$pkgdir/usr/share/dlua/discord_clean.lua"
  install -Dm644 "$srcdir/package/dist/fengari-web.js" "$pkgdir/usr/share/dlua/fengari-web.js"
  install -Dm644 packaging/dlua-studio.desktop "$pkgdir/usr/share/applications/dlua-studio.desktop"
  install -Dm644 packaging/95-dlua-reinitialize.hook "$pkgdir/usr/share/libalpm/hooks/95-dlua-reinitialize.hook"
  install -Dm755 packaging/dlua-update-hook "$pkgdir/usr/lib/dlua/dlua-update-hook"
  install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
  install -Dm644 "$srcdir/package/LICENSE" "$pkgdir/usr/share/licenses/$pkgname/fengari-web-LICENSE"
  install -Dm644 packaging/THIRD-PARTY-LICENSES "$pkgdir/usr/share/licenses/$pkgname/THIRD-PARTY-LICENSES"
}
