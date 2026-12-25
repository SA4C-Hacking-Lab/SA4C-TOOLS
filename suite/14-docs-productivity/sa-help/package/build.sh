TERMUX_PKG_HOMEPAGE="https://github.com/SA4C2589/SA4C-TERMINAL-"
TERMUX_PKG_DESCRIPTION="SA4C tool finder and help (offline catalog)"
TERMUX_PKG_LICENSE="Apache-2.0"
TERMUX_PKG_MAINTAINER="SA4C"
TERMUX_PKG_VERSION="1.0.0"
TERMUX_PKG_SKIP_SRC_EXTRACT=true
TERMUX_PKG_PLATFORM_INDEPENDENT=true
TERMUX_PKG_DEPENDS="python"

# Copy src/sa-help and vendor/catalog.json next to this file before building.
termux_step_make_install() {
	install -Dm755 "$TERMUX_PKG_BUILDER_DIR/sa-help" "$TERMUX_PREFIX/bin/sa-help"
	sed -i "1s|.*|#!${TERMUX_PREFIX}/bin/python|" "$TERMUX_PREFIX/bin/sa-help"
	install -Dm644 "$TERMUX_PKG_BUILDER_DIR/catalog.json" "$TERMUX_PREFIX/lib/sa-help/catalog.json"
}
