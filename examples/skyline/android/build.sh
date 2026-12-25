#!/bin/bash
# bash build.sh GAME THREE KEY OUT.apk     wraps the finished game into an Android app that needs no network
#   GAME   folder with index.html, the scripts and all data, as it runs in the browser      THREE  node_modules/three
#   KEY    your own signing key (PKCS12). Made on the first run; keep it, Android only updates an app that is signed with the same key. Never commit it. Password in KEY_PASS (default "akishatti")
# Needs java 17+, node, curl. No Android SDK: aapt2, d8 and apksig come from Google's Maven (Apache 2.0, BSD), the Android classes from Robolectric's build of the open source release (Apache 2.0). 220 MB, fetched once into ~/.cache/apk-tools or TOOLS
set -e -o pipefail; JAVA=$(dirname "$(dirname "$(realpath "$(command -v javac)")")"); GAME=$(realpath "$1"); THREE=$(realpath "$2"); KEY=$(realpath -m "$3"); OUT=$(realpath -m "$4"); HERE=$(cd "$(dirname "$0")"; pwd); T=${TOOLS:-$HOME/.cache/apk-tools}; P=${KEY_PASS:-akishatti}; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; mkdir -p "$T"
G=https://dl.google.com/dl/android/maven2/com/android/tools; A=15-robolectric-14663667
get() { [ -s "$T/$1" ] || { curl -sSfL -o "$T/$1.part" "$2" && mv "$T/$1.part" "$T/$1"; }; }
get aapt2.jar $G/build/aapt2/9.5.3-16666295/aapt2-9.5.3-16666295-linux.jar; get r8.jar $G/r8/9.6.3/r8-9.6.3.jar; get apksig.jar $G/build/apksig/9.5.3/apksig-9.5.3.jar
get android-all.jar https://maven-central.storage-download.googleapis.com/maven2/org/robolectric/android-all/$A/android-all-$A.jar
[ -x "$T/aapt2" ] || { (cd "$T" && jar xf aapt2.jar aapt2 && chmod +x aapt2); }
# the page: three.js and the letters come along
R=$W/assets/www; mkdir -p $R/three/addons/loaders $R/three/addons/utils $R/fonts; cp -r "$GAME"/. $R/; cp "$THREE"/build/three.{module,core}.min.js "$THREE"/LICENSE $R/three/; cp "$THREE"/examples/jsm/loaders/GLTFLoader.js $R/three/addons/loaders/; cp "$THREE"/examples/jsm/utils/{BufferGeometryUtils,SkeletonUtils}.js $R/three/addons/utils/
F=https://cdn.jsdelivr.net/npm/@fontsource/barlow-condensed@5.3.1; for f in latin-600-normal latin-ext-600-normal latin-800-italic latin-ext-800-italic; do get $f.woff2 $F/files/barlow-condensed-$f.woff2; cp "$T/$f.woff2" $R/fonts/; done; get OFL.txt $F/LICENSE; cp "$T/OFL.txt" $R/fonts/
node - "$R/index.html" <<'JS'
const fs = require('fs'), p = process.argv[2]; let h = fs.readFileSync(p, 'utf8'); const face = (w, s) => ['latin-ext', 'latin'].map(r => `@font-face{font-family:"Barlow Condensed";font-weight:${w};font-style:${s};font-display:block;src:url(fonts/${r}-${w}-${s}.woff2) format("woff2");unicode-range:${r === 'latin' ? 'U+0000-00FF,U+0131,U+0152-0153,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212' : 'U+0100-0130,U+0132-0151,U+0154-02BA,U+1E00-1E9F,U+1EF2-1EFF'}}`).join('\n');
const n = h.replace(/<link rel="stylesheet" href="https:\/\/fonts[^>]*>\n?/, '').replace('<style>', `<style>\n${face(600, 'normal')}\n${face(800, 'italic')}`).replace(/<script type="importmap">.*?<\/script>/s, '<script type="importmap">{"imports":{"three":"./three/three.module.min.js","three/addons/":"./three/addons/"}}</script>');
if (/https?:\/\//.test(n.replace(/http:\/\/www\.w3\.org\S*/g, ''))) throw new Error('the page still asks the network for something'); fs.writeFileSync(p, n);
JS
cd "$W"; "$T/aapt2" compile --dir "$HERE/res" -o res.zip; "$T/aapt2" link -I "$T/android-all.jar" --manifest "$HERE/AndroidManifest.xml" -A assets --java gen -o base.apk res.zip
quiet() { "$@" 2>&1 | { grep -v "^Picked up\|^Note:\|warning: \[options\]\|^[0-9]* warning" || true; }; }
quiet javac -nowarn --release 8 -cp "$T/android-all.jar" -d cls "$HERE"/src/*.java gen/dev/letadev/akishatti/R.java; quiet java -cp "$T/r8.jar" com.android.tools.r8.D8 --release --min-api 24 --lib "$JAVA" --lib "$T/android-all.jar" --output . $(find cls -name '*.class'); quiet jar uMf base.apk classes.dex
[ -s "$KEY" ] || { keytool -genkeypair -storetype PKCS12 -keystore "$KEY" -storepass "$P" -alias game -keyalg RSA -keysize 3072 -validity 12000 -dname "CN=Letadev" 2>/dev/null; echo "new key: $KEY"; }
quiet java -cp "$T/apksig.jar" "$HERE/Sign.java" base.apk "$OUT" "$KEY" "$P"; rm -f "$OUT.idsig"; "$T/aapt2" dump badging "$OUT" | grep -E "^package|sdkVersion|targetSdk|application-label:|launchable|uses-perm"; ls -la "$OUT"
