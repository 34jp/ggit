# Maintainer: 34dev
pkgname=ggit
pkgver=1.1.0
pkgrel=1
pkgdesc="g - git, aber einfacher (git/gh wrapper: g push, g pull, g create, g delete)"
arch=('any')
url="https://github.com/34jp/ggit"
license=('MIT')
depends=('python' 'git' 'github-cli')
source=('g.py' 'LICENSE')
sha256sums=('SKIP' 'SKIP')

package() {
  install -Dm755 "$srcdir/g.py" "$pkgdir/usr/bin/g"
  install -Dm644 "$srcdir/LICENSE" "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
