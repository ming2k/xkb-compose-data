prefix ?= /usr/local
datadir ?= $(prefix)/share
localedir ?= $(datadir)/X11/locale
tables := data/compose.dir data/locale.alias $(wildcard data/*/Compose)

.PHONY: install check
install:
	@set -e; for table in $(tables); do \
		install -Dm644 "$$table" "$(DESTDIR)$(localedir)/$${table#data/}"; \
	done
	install -Dm644 LICENSE "$(DESTDIR)$(datadir)/licenses/xkb-compose-data/LICENSE"
	install -Dm644 COPYING.libX11 "$(DESTDIR)$(datadir)/licenses/xkb-compose-data/COPYING.libX11"

check:
	@set -eu; tmp=$$(mktemp -d); trap 'rm -r "$$tmp"' EXIT; \
	$(MAKE) install prefix=/usr DESTDIR="$$tmp"; \
	unset XCOMPOSEFILE; export HOME="$$tmp" XDG_CONFIG_HOME="$$tmp/config" XLOCALEDIR="$$tmp/usr/share/X11/locale"; \
	for table in "$$XLOCALEDIR"/*.UTF-8/Compose; do xkbcli compile-compose --test "$$table"; done; \
	$(CC) $(CFLAGS) tests/compose.c -o "$$tmp/check" $$(pkg-config --cflags --libs xkbcommon); \
	"$$tmp/check"
