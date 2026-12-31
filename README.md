# xkb-compose-data

Compose tables and locale mappings for libxkbcommon. This package provides
dead-key and Compose sequences without installing an X server, XWayland or
the libX11 shared library. It works independently of the display protocol.
Keyboard layouts are supplied separately by xkeyboard-config.

## Try it without installing

From the checkout, with xkbcli installed, run

```sh
XLOCALEDIR="$PWD/data" xkbcli compile-compose --locale C.UTF-8 --test
```

User overrides such as XCOMPOSEFILE and ~/.XCompose still take precedence.
Use a clean profile when testing the packaged defaults. See the
[libxkbcommon search order](https://xkbcommon.org/doc/current/group__compose.html).

## Package it

```sh
make install prefix=/usr DESTDIR="$PWD/stage"
```

Only Make and standard installation utilities are needed. The staged files
under /usr/share/X11/locale match the default lookup path on Theseus.
Check file ownership before installing on systems where libX11 or a locale
package already provides these files. To keep a separate tree, override
`localedir` and point XLOCALEDIR at the installed directory.

## Verify and update

Run `make check` with a C compiler, pkg-config, libxkbcommon headers and
xkbcli. The check stages files under a temporary root, compiles the UTF-8
tables, exercises dead keys in four locales and checks a user override.
Legacy mappings are retained from upstream and have no input coverage here.

The snapshot comes from the nls directory of
[libX11 1.8.14](https://www.x.org/pub/individual/lib/libX11-1.8.14.tar.xz).
Run `python3 update.py /path/to/libX11-1.8.14.tar.xz` with GNU cpp to
regenerate it. The script verifies the archive digest, applies the upstream
preprocessing rules and uses %S for relocatable system table includes.
Review changes to the digest, source rules and notices on each update.

The packaging and tests use the [MIT license](LICENSE). Upstream data
retains the [X.Org notices](COPYING.libX11).
