TERMUX_PKG_HOMEPAGE="https://github.com/SA4C-Hacking-Lab/SA4C-TOOLS"
TERMUX_PKG_DESCRIPTION="SA4C post-quantum file encryption"
TERMUX_PKG_LICENSE="Apache-2.0"
TERMUX_PKG_MAINTAINER="SA4C"
TERMUX_PKG_VERSION="1.0.0"
TERMUX_PKG_SKIP_SRC_EXTRACT=true
TERMUX_PKG_PLATFORM_INDEPENDENT=true
TERMUX_PKG_DEPENDS="python, python-cryptography, openssl"

termux_step_make_install() {
	install -Dm755 "$TERMUX_PKG_BUILDER_DIR/sa-pqlock" "$TERMUX_PREFIX/bin/sa-pqlock"
	sed -i "1s|.*|#!${TERMUX_PREFIX}/bin/python|" "$TERMUX_PREFIX/bin/sa-pqlock"
}
