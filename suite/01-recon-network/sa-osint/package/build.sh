TERMUX_PKG_HOMEPAGE="https://github.com/SA4C-Hacking-Lab/SA4C-TERMINAL"
TERMUX_PKG_DESCRIPTION="SA4C email OSINT recon: mail security, username reuse, multi-provider breach check"
TERMUX_PKG_LICENSE="Apache-2.0"
TERMUX_PKG_MAINTAINER="SA4C"
TERMUX_PKG_VERSION="2.0.0"
TERMUX_PKG_SKIP_SRC_EXTRACT=true
TERMUX_PKG_PLATFORM_INDEPENDENT=true
TERMUX_PKG_DEPENDS="python"

termux_step_make_install() {
	install -Dm755 "$TERMUX_PKG_BUILDER_DIR/sa-osint" "$TERMUX_PREFIX/bin/sa-osint"
	sed -i "1s|.*|#!${TERMUX_PREFIX}/bin/python|" "$TERMUX_PREFIX/bin/sa-osint"
}
