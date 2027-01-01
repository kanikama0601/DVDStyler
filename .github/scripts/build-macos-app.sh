#!/usr/bin/env bash
# Build a self-contained DVDStyler.app and .dmg for the Mac this runs on
# (x86_64 on Intel, arm64 on Apple Silicon).
#
# Run from the root of a DVDStyler checkout. The libraries (FFmpeg, wxWidgets,
# wxSVG, cairo, ...) and the command-line programs DVDStyler runs (ffmpeg,
# dvdauthor, spumux, mplex, mkisofs) are built from source and linked
# statically, for two reasons: Homebrew's libraries only run on the macOS
# version they were built on or newer, and Homebrew no longer has most of them
# for Intel Macs. The result needs nothing but macOS itself.
#
# Needs: Xcode command line tools, and autoconf, automake, pkgconf, meson,
# ninja, nasm (Intel only), gettext, xmlto and docbook-xsl.
#
# Layout of the .app (what wxFindDataDirectory and dvdstyler.cpp look for):
#   Contents/MacOS/      DVDStyler and the programs it runs
#   Contents/Resources/  icon, fonts.conf
#   Contents/{backgrounds,buttons,data,docs,objects,rc,templates,transitions,locale}
#
# Usage: build-macos-app.sh [deps [ffmpeg|wx|libs|tools|wxsvg]...|build|package|test|all]
#   (ffmpeg, wx and libs do not depend on each other; tools needs libs, and
#   wxsvg needs all three)
# Environment: DEPS_PREFIX (cacheable), WORK, OUT_DIR, JOBS,
#   MACOSX_DEPLOYMENT_TARGET (oldest macOS the app runs on)
# CI rebuilds the dependencies when the part of this file up to "# End of
# dependencies" changes: its cache key is a hash of that part.
set -euo pipefail

export MACOSX_DEPLOYMENT_TARGET=${MACOSX_DEPLOYMENT_TARGET:-11.0}
ARCH=$(uname -m)
SRC_DIR=$PWD
WORK=${WORK:-$HOME/dvdstyler-work}
DEPS_PREFIX=${DEPS_PREFIX:-$HOME/dvdstyler-deps}
OUT_DIR=${OUT_DIR:-$PWD/dist}
JOBS=${JOBS:-$(sysctl -n hw.ncpu)}

VERSION=$(sed -n 's/^AC_INIT(\[DVDStyler\],\[\([^]]*\)\].*/\1/p' configure.ac)
[ -n "$VERSION" ] || { echo "cannot read version from configure.ac" >&2; exit 1; }
NAME=DVDStyler-$VERSION-macos-$ARCH
APP=$WORK/dmg/DVDStyler.app

# The cc and make in /usr/bin make the compiler search /usr/local, where
# Homebrew is on Intel Macs. The tools they stand for do not.
SDKROOT=$(xcrun --show-sdk-path)
PATH=$(dirname "$(xcrun -f clang)"):$(dirname "$(xcrun -f make)"):$PATH
export SDKROOT CC=clang CXX=clang++ OBJC=clang OBJCXX=clang++
unset CPATH LIBRARY_PATH
export PATH=$DEPS_PREFIX/bin:$PATH
# Only our own libraries: LIBDIR (unlike PATH) replaces the default search
# path, so Homebrew or MacPorts libraries are never picked up.
export PKG_CONFIG_LIBDIR=$DEPS_PREFIX/lib/pkgconfig
unset PKG_CONFIG_PATH
export PKG_CONFIG="pkg-config --static"

step() { echo; echo "=== $* ==="; }

# unpack <dir> <sha256> <url>: download, verify and unpack into $WORK/<dir>,
# and change to it.
unpack() {
  local file=$WORK/downloads/$1.tar
  mkdir -p "$WORK/downloads"
  [ -f "$file" ] || { curl -fsSL --retry 3 -o "$file.part" "$3" && mv "$file.part" "$file"; }
  echo "$2  $file" | shasum -a 256 -c -
  rm -rf "${WORK:?}/$1" && mkdir -p "$WORK/$1"
  tar -xf "$file" -C "$WORK/$1" --strip-components=1
  cd "$WORK/$1"
}

conf() { ./configure --prefix="$DEPS_PREFIX" --disable-shared --enable-static --disable-dependency-tracking "$@"; }
mk() { make -j"$JOBS" && make install; }
meson_build() {
  meson setup build --prefix="$DEPS_PREFIX" --libdir=lib --buildtype=release \
    --default-library=static --wrap-mode=nofallback "$@"
  ninja -C build -j"$JOBS" install
}

dep_ffmpeg() {
  step "FFmpeg 9.0.2"
  unpack ffmpeg 8c3850283eb25fa026482078a04051e0be17347b09ef81a0849bec15a96e002e \
    https://ffmpeg.org/releases/ffmpeg-9.0.2.tar.xz
  # --disable-autodetect keeps out whatever the build machine has installed;
  # everything DVDs need (mpeg2video, ac3, mp2) is built in.
  ./configure --prefix="$DEPS_PREFIX" --enable-static --disable-shared \
    --enable-gpl --enable-version3 --disable-autodetect --enable-zlib --enable-iconv \
    --disable-doc --disable-debug --disable-ffplay --extra-libs=-liconv
  mk
  # configure takes iconv to be part of macOS's libc, so the .pc file lacks it.
  sed -i '' '/^Libs.private:/s/$/ -liconv/' "$PKG_CONFIG_LIBDIR/libavcodec.pc"
}

dep_wx() {
  step "wxWidgets 3.2.12"
  unpack wx a62719bb5e1dcc41c1a6fc1eecd499c7ee8521f70402c7b1bb3342a1e16344e0 \
    https://github.com/wxWidgets/wxWidgets/releases/download/v3.2.12/wxWidgets-3.2.12.tar.bz2
  ./configure --prefix="$DEPS_PREFIX" --disable-shared --with-osx_cocoa --with-macosx-version-min="$MACOSX_DEPLOYMENT_TARGET" \
    --enable-unicode --enable-mediactrl \
    --with-libjpeg=builtin --with-libpng=builtin --with-libtiff=builtin \
    --with-regex=builtin --with-zlib=sys --with-expat=sys --without-liblzma \
    --without-opengl --disable-webview --disable-webrequest --disable-secretstore \
    --disable-tests
  mk
  # DVDStyler uses libjpeg itself too. Give it wxWidgets' copy: that has the
  # usual function names, so a second libjpeg would get mixed up with it.
  cp src/jpeg/{jpeglib,jconfig,jmorecfg,jerror}.h "$DEPS_PREFIX/include/"
  ln -sf libwxjpeg-3.2.a "$DEPS_PREFIX/lib/libjpeg.a"
}

# pkg-config files for libraries that come with macOS
system_pc() { # name version libs cflags
  mkdir -p "$PKG_CONFIG_LIBDIR"
  printf 'Name: %s\nDescription: macOS system library\nVersion: %s\nLibs: %s\nCflags: %s\n' \
    "$1" "$2" "$3" "$4" > "$PKG_CONFIG_LIBDIR/$1.pc"
}

dep_libs() {
  system_pc zlib 1.2.12 -lz ""
  system_pc expat 2.5.0 -lexpat ""
  system_pc libxml-2.0 2.9.13 -lxml2 "-I$(xcrun --show-sdk-path)/usr/include/libxml2"

  step "libpng"
  unpack libpng 4df396518620a7aa3651443e87d1b2862e4e88cad135a8b93423e01706232307 \
    https://downloads.sourceforge.net/project/libpng/libpng16/1.6.50/libpng-1.6.50.tar.xz
  conf && mk

  step "FreeType"
  unpack freetype 0550350666d427c74daeb85d5ac7bb353acba5f76956395995311a9c6f063289 \
    https://downloads.sourceforge.net/project/freetype/freetype2/2.13.3/freetype-2.13.3.tar.xz
  ./configure --prefix="$DEPS_PREFIX" --disable-shared --enable-static \
    --enable-freetype-config \
    --with-zlib=yes --with-png=yes --with-bzip2=no --with-brotli=no --with-harfbuzz=no
  mk

  step "fontconfig"
  unpack fontconfig 6a33dc555cc9ba8b10caf7695878ef134eeb36d0af366041f639b1da9b6ed220 \
    https://www.freedesktop.org/software/fontconfig/release/fontconfig-2.16.0.tar.xz
  conf --disable-docs --disable-nls --disable-cache-build \
    --sysconfdir="$DEPS_PREFIX/etc" --localstatedir="$DEPS_PREFIX/var"
  mk

  step "libexif"
  unpack libexif 62f74cf3bf673a6e24d2de68f6741643718541f83aca5947e76e3978c25dce83 \
    https://github.com/libexif/libexif/releases/download/v0.6.25/libexif-0.6.25.tar.xz
  conf --disable-nls --disable-docs && mk

  step "pixman"
  unpack pixman d09c44ebc3bd5bee7021c79f922fe8fb2fb57f7320f55e97ff9914d2346a591c \
    https://cairographics.org/releases/pixman-0.46.4.tar.gz
  meson_build -Dtests=disabled -Ddemos=disabled -Dgtk=disabled -Dopenmp=disabled

  step "cairo"
  unpack cairo 445ed8208a6e4823de1226a74ca319d3600e83f6369f99b14265006599c32ccb \
    https://cairographics.org/releases/cairo-1.18.4.tar.xz
  meson_build -Dquartz=enabled -Dfreetype=enabled -Dfontconfig=enabled -Dpng=enabled \
    -Dxlib=disabled -Dxcb=disabled -Dglib=disabled -Dtests=disabled \
    -Dspectre=disabled -Dsymbol-lookup=disabled -Dlzo=disabled
}

dep_tools() {
  step "dvdauthor 0.7.2"
  unpack dvdauthor 3020a92de9f78eb36f48b6f22d5a001c47107826634a785a62dfcd080f612eb7 \
    https://downloads.sourceforge.net/project/dvdauthor/dvdauthor-0.7.2.tar.gz
  conf --disable-dvdunauthor \
    CPPFLAGS="-I$DEPS_PREFIX/include" LDFLAGS="-L$DEPS_PREFIX/lib"
  make -C src -j"$JOBS" dvdauthor spumux
  install -m755 src/dvdauthor src/spumux "$DEPS_PREFIX/bin/"

  step "mplex (mjpegtools 2.2.1)"
  # Only mplex and the utils/ files it uses, as in build-windows-portable.sh.
  unpack mjpegtools b180536d7d9960b05e0023a197b00dcb100929a49aab71d19d55f4a1b210f49a \
    https://downloads.sourceforge.net/project/mjpeg/mjpegtools/2.2.1/mjpegtools-2.2.1.tar.gz
  mkdir mplex-build
  cat > mplex-build/config.h <<'CFG'
#define VERSION "2.2.1"
#define PACKAGE "mjpegtools"
#define HAVE_GETOPT_H 1
#define HAVE_GETOPT_LONG 1
#define HAVE_LROUND 1
#define HAVE_STDINT_H 1
#define HAVE_INTTYPES_H 1
#define HAVE_SYS_TYPES_H 1
#define HAVE_UNISTD_H 1
#define STDC_HEADERS 1
CFG
  local f
  for f in mjpeg_logging mpegconsts yuv4mpeg_ratio yuv4mpeg; do
    cc -O2 -Implex-build -Iutils -I. -c "utils/$f.c" -o "mplex-build/$f.o"
  done
  for f in mplex/*.cpp; do
    c++ -O2 -std=gnu++98 -Implex-build -Iutils -I. -c "$f" -o "mplex-build/$(basename "$f" .cpp).o"
  done
  c++ -o "$DEPS_PREFIX/bin/mplex" mplex-build/*.o

  step "mkisofs (cdrtools 3.02a09)"
  unpack cdrtools c7e4f732fb299e9b5d836629dadf5512aa5e6a5624ff438ceb1d056f4dcb07c2 \
    https://downloads.sourceforge.net/project/cdrtools/alpha/cdrtools-3.02a09.tar.gz
  rm -f lib*/*_p.mk # profiled libraries
  # Nor should this search Homebrew's folder
  sed -i '' -e 's|-L/usr/local/lib||' -e 's|/usr/local/include||' DEFAULTS/Defaults.{darwin,mac-os10}
  # Its makefiles are not safe to run in parallel.
  # Its old C needs some of clang's errors turned off, in configure too.
  local flags="-O2 -Wno-implicit-int -Wno-implicit-function-declaration -Wno-incompatible-function-pointer-types"
  # Walking the stack, to find the program's name, crashes on arm64.
  flags+=" -DNO_SCANSTACK"
  # It knows macOS on x86_64, but is too old to have rules for arm64.
  ln -s i386-darwin-clang.rul RULES/arm64-darwin-clang.rul
  ln -s power-macintosh-darwin-cc.rul RULES/arm64-darwin-cc.rul
  CFLAGS=$flags make GMAKE_NOWARN=true CFLAGS="$flags"
  install -m755 mkisofs/OBJ/*/mkisofs "$DEPS_PREFIX/bin/"
}

dep_wxsvg() {
  step "wxSVG 1.5.25"
  unpack wxsvg 5bf6ac6831b54bd19aef48cde8fa0572dbb63f30aee9d5323f6be6b3f326534b \
    https://downloads.sourceforge.net/wxsvg/wxsvg-1.5.25.tar.bz2
  conf --with-wx-config="$DEPS_PREFIX/bin/wx-config"
  # Only the library, not the svgview sample. LIBS= because libtool would
  # otherwise put the wxWidgets .a files inside libwxsvg.a, which breaks it.
  make -C src -j"$JOBS" LIBS=
  make -C src LIBS= install
  make -C include install
  make install-pkgconfigDATA
  # On macOS wxSVG draws text with Quartz instead of pango, but its .pc file
  # names pango anyway, and not the libraries a static link needs.
  sed -i '' 's/^Requires.private:.*/Requires.private: cairo, expat, libexif, libavformat, libavcodec, libswscale, libavutil/' \
    "$PKG_CONFIG_LIBDIR/libwxsvg.pc"
}

build_deps() {
  local d
  mkdir -p "$DEPS_PREFIX/bin" "$WORK"
  [ $# -gt 0 ] || set -- ffmpeg wx libs tools wxsvg
  for d in "$@"; do
    if [ -e "$DEPS_PREFIX/.built-$d" ]; then echo "$d: already built"; continue; fi
    "dep_$d"
    touch "$DEPS_PREFIX/.built-$d"
    cd "$SRC_DIR"
  done
}

# End of dependencies

build_dvdstyler() {
  step "DVDStyler $VERSION"
  # DVDStyler has no out-of-tree builds: use a copy to keep the checkout clean.
  rm -rf "$WORK/build" "$WORK/stage" && mkdir -p "$WORK/build"
  tar -C "$SRC_DIR" --exclude=./.git --exclude=./dist -cf - . | tar -C "$WORK/build" -xf -
  cd "$WORK/build"
  ./autogen.sh
  ./configure --prefix=/usr/local --with-wx-config="$DEPS_PREFIX/bin/wx-config" \
    CPPFLAGS="-I$DEPS_PREFIX/include" LDFLAGS="-L$DEPS_PREFIX/lib"
  make -j"$JOBS"
  make install DESTDIR="$WORK/stage"
  cd "$SRC_DIR"
}

package() {
  step "Assembling $NAME"
  local C=$APP/Contents S=$WORK/stage/usr/local f bad=0
  rm -rf "$WORK/dmg" && mkdir -p "$C/MacOS" "$C/Resources"
  cp "$S/bin/dvdstyler" "$C/MacOS/DVDStyler"
  for f in ffmpeg ffprobe dvdauthor spumux mplex mkisofs; do cp "$DEPS_PREFIX/bin/$f" "$C/MacOS/"; done
  cp -R "$S/share/dvdstyler/" "$C/"
  cp -R "$S/share/locale" "$C/locale"
  cp "$WORK/build/Info.plist" "$C/"
  /usr/libexec/PlistBuddy -c "Add :LSMinimumSystemVersion string $MACOSX_DEPLOYMENT_TARGET" "$C/Info.plist"
  printf 'APPL????' > "$C/PkgInfo"
  cp src/rc/dvdstyler.icns "$C/Resources/DVDStyler.icns"
  cat > "$C/Resources/fonts.conf" <<'CONF'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <dir>/System/Library/Fonts</dir>
  <dir>/Library/Fonts</dir>
  <dir>~/Library/Fonts</dir>
  <cachedir prefix="xdg">fontconfig</cachedir>
</fontconfig>
CONF

  for f in "$C"/MacOS/*; do
    strip -x "$f"
    # Anything outside these two folders would be missing on other Macs.
    if otool -L "$f" | tail -n +2 | grep -vE '^[[:space:]]+(/usr/lib/|/System/Library/)'; then
      echo "::error::$(basename "$f") uses a library that is not part of macOS"; bad=1
    fi
  done
  [ $bad = 0 ]

  # Ad-hoc signature: Apple Silicon refuses to run unsigned programs. It does
  # not replace signing and notarizing with an Apple Developer ID.
  for f in "$C"/MacOS/*; do [ "$f" = "$C/MacOS/DVDStyler" ] || codesign --force -s - "$f"; done
  codesign --force -s - "$APP"
  codesign --verify --deep --strict "$APP"

  ln -s /Applications "$WORK/dmg/Applications"
  cp COPYING ChangeLog "$WORK/dmg/"
  mkdir -p "$OUT_DIR"
  hdiutil create -volname DVDStyler -srcfolder "$WORK/dmg" -fs HFS+ -format UDZO -ov "$OUT_DIR/$NAME.dmg"
  (cd "$OUT_DIR" && shasum -a 256 "$NAME.dmg" > "$NAME.dmg.sha256")
  ls -l "$OUT_DIR"
}

# Mount the finished .dmg and have the app in it author a DVD with a menu
# (ffmpeg, mplex, spumux, dvdauthor), then make an ISO of it (mkisofs).
test_dmg() {
  step "Testing $NAME.dmg"
  local T=$WORK/test bin pid i ok=1
  rm -rf "$T" && mkdir -p "$T/mnt" "$T/home/Library/Preferences" "$T/out" "$T/tmp"
  hdiutil attach -readonly -nobrowse -mountpoint "$T/mnt" "$OUT_DIR/$NAME.dmg" >/dev/null
  # shellcheck disable=SC2064
  trap "hdiutil detach -force '$T/mnt' >/dev/null" EXIT
  bin=$T/mnt/DVDStyler.app/Contents/MacOS

  "$bin/ffmpeg" -hide_banner -loglevel error -f lavfi -i testsrc=size=720x576:rate=25 -frames:v 1 "$T/bg.jpg"
  "$bin/ffmpeg" -hide_banner -loglevel error -f lavfi -i testsrc=size=720x576:rate=25 \
    -f lavfi -i sine=frequency=440:sample_rate=48000 -t 5 -target pal-dvd "$T/title.mpg"
  "$bin/ffmpeg" -hide_banner -loglevel error -f lavfi -i sine=frequency=660:sample_rate=48000 \
    -t 3 -c:a mp2 -b:a 192k "$T/menu.mp2"
  cat > "$T/test.dvds" <<XML
<?xml version="1.0" encoding="utf-8"?>
<dvdstyler format="4" name="TEST" videoFormat="2" audioFormat="3" aspectRatio="1">
  <vmgm><menus><video format="pal"/><pgc entry="title"><vob pause="inf"><audio>$T/menu.mp2</audio><menu videoFormat="PAL" aspectRatio="1">
    <svg width="720" height="576"><rect width="720" height="576" id="backgroundColour" fill="#2040a0"/>
    <image width="720" height="576" id="background" xlink:href="$T/bg.jpg"/></svg>
  </menu></vob></pgc></menus></vmgm>
  <titleset><titles><video format="pal"/><pgc><vob file="$T/title.mpg"></vob></pgc></titles></titleset>
</dvdstyler>
XML
  # A home folder of its own, so the test neither sees nor changes the
  # settings of whoever runs it. LanguageCode skips the language dialog of the
  # first start, CacheClearPrompt=1 the question at exit,
  # Preview/Do=0 the message that VLC is missing. Without the current Version
  # DVDStyler drops settings as outdated.
  printf 'Version=%s\n[Interface]\nLanguageCode=en\nCacheClearPrompt=1\n[Generate]\nUseMplexForMenus=1\n[Preview]\nDo=0\n' "$VERSION" \
    > "$T/home/Library/Preferences/DVDStyler Preferences"
  # A bare PATH, so nothing installed on this machine can stand in for a
  # program missing from the app.
  env -i HOME="$T/home" CFFIXED_USER_HOME="$T/home" TMPDIR="$T/tmp" PATH=/usr/bin:/bin LANG=en_US.UTF-8 \
    "$bin/DVDStyler" -s -e -t "$T/tmp" -o "$T/out" "$T/test.dvds" > "$T/log.txt" 2>&1 &
  pid=$!
  for ((i = 0; i < ${TEST_TIMEOUT:-180}; i++)); do kill -0 $pid 2>/dev/null || break; sleep 1; done
  if kill -0 $pid 2>/dev/null; then
    echo "::error::DVDStyler did not exit in time"
    sample $pid 2 -file "$T/hang.txt" >/dev/null 2>&1 || true
    # Only on a CI machine: elsewhere this is somebody's own screen.
    [ -z "${CI:-}" ] || screencapture -x "$T/screenshot.png" || true
    kill -9 $pid; ok=0
  fi
  wait $pid || { echo "DVDStyler exit code: $?"; ok=0; }
  cat "$T/log.txt"
  ls -lR "$T/out"
  [ -s "$T/out/VIDEO_TS/VIDEO_TS.IFO" ] && [ -s "$T/out/VIDEO_TS/VTS_01_1.VOB" ] || ok=0
  grep -q 'Executing command: .*mplex' "$T/log.txt" || { echo "mplex did not run"; ok=0; }
  # Subtitles: spumux has to draw text with a macOS font.
  printf '1\n00:00:01,000 --> 00:00:03,000\nDVDStyler\n' > "$T/sub.srt"
  cat > "$T/sub.xml" <<XML
<subpictures format="PAL"><stream><textsub filename="$T/sub.srt" font="/System/Library/Fonts/Helvetica.ttc" characterset="UTF-8" fontsize="28"/></stream></subpictures>
XML
  "$bin/spumux" -P "$T/sub.xml" < "$T/title.mpg" > "$T/title-sub.mpg" 2> "$T/spumux.txt" || ok=0
  cat "$T/spumux.txt"
  grep -q '1 subtitles added' "$T/spumux.txt" || { echo "spumux added no subtitle"; ok=0; }
  [ $ok = 0 ] || "$bin/mkisofs" -quiet -V TEST -o "$T/test.iso" -dvd-video "$T/out" || ok=0
  [ -s "$T/test.iso" ] || ok=0
  [ $ok = 1 ] || { echo "::error::test of $NAME.dmg failed"; exit 1; }
  echo "PASS: DVD and ISO image made with the app from $NAME.dmg"
}

cmd=${1:-all}
[ $# = 0 ] || shift
case "$cmd" in
  deps) build_deps "$@" ;;
  build) build_dvdstyler ;;
  package) package ;;
  test) test_dmg ;;
  all) build_deps; build_dvdstyler; package; test_dmg ;;
  *) echo "unknown step $cmd" >&2; exit 2 ;;
esac
