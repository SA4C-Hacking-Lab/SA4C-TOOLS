TERMUX_PKG_HOMEPAGE="https://github.com/SA4C2589/SA4C-TERMINAL-"
TERMUX_PKG_DESCRIPTION="SA4C YAML checker and converter (bundles PyYAML 6.0.3)"
TERMUX_PKG_LICENSE="Apache-2.0, MIT"
TERMUX_PKG_MAINTAINER="SA4C"
TERMUX_PKG_VERSION="1.0.0"
TERMUX_PKG_SKIP_SRC_EXTRACT=true
TERMUX_PKG_PLATFORM_INDEPENDENT=true
TERMUX_PKG_DEPENDS="python"

# Copy src/sa-yaml and vendor/yaml next to this file before building.
termux_step_make_install() {
	install -Dm755 "$TERMUX_PKG_BUILDER_DIR/sa-yaml" "$TERMUX_PREFIX/bin/sa-yaml"
	sed -i "1s|.*|#!${TERMUX_PREFIX}/bin/python|" "$TERMUX_PREFIX/bin/sa-yaml"
	mkdir -p "$TERMUX_PREFIX/lib/sa-yaml"
	cp -r "$TERMUX_PKG_BUILDER_DIR/yaml" "$TERMUX_PREFIX/lib/sa-yaml/"
}
