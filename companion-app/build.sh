#!/bin/sh
# Builds Amelia Live. Needs: aapt2, apksigner, zipalign, dx (dalvik-exchange), javac, android.jar, zip.
#   KEYSTORE=/path/to/key.jks KEYSTORE_PASS=... ./build.sh
set -eu
cd "$(dirname "$0")"
: "${KEYSTORE:?set KEYSTORE}" "${KEYSTORE_PASS:?set KEYSTORE_PASS}"
export KEYSTORE_PASS
ANDROID_JAR=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}
rm -rf build && mkdir -p build/classes
cp -r web build/web
if [ -n "${RELAY_URL:-}" ]; then printf "window.AMELIA_RELAY_URL = '%s';\n" "$RELAY_URL" > build/web/config.js; fi
aapt2 compile --dir android/res -o build/res.zip
aapt2 link -o build/unsigned.apk -I "$ANDROID_JAR" --manifest android/AndroidManifest.xml -A build/web \
  --min-sdk-version 26 --target-sdk-version 34 --version-code 4 --version-name 1.0.3 build/res.zip
javac -nowarn -source 8 -target 8 -bootclasspath "$ANDROID_JAR" -d build/classes android/java/org/amelia/live/MainActivity.java
dalvik-exchange --dex --min-sdk-version=26 --output=build/classes.dex build/classes
(cd build && zip -q unsigned.apk classes.dex)
zipalign -f 4 build/unsigned.apk build/aligned.apk
apksigner sign --ks "$KEYSTORE" --ks-pass env:KEYSTORE_PASS --out build/AmeliaLive-1.0.3.apk build/aligned.apk
apksigner verify build/AmeliaLive-1.0.3.apk
echo "built build/AmeliaLive-1.0.3.apk"
