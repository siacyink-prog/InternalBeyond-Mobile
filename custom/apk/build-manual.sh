#!/bin/bash
set -e
export JAVA_HOME=$HOME/workspace/tools/jdk17
export PATH="$JAVA_HOME/bin:$PATH"
SDK=$HOME/workspace/tools/android-sdk
BT=$SDK/build-tools/34.0.0
AJAR=$SDK/platforms/android-34/android.jar
APP=$HOME/workspace/ib-apk
OUT=$APP/build-manual
PASS=$(cat $APP/keystore/pass.txt)
rm -rf $OUT && mkdir -p $OUT/gen $OUT/classes $OUT/dex

echo "[1/6] aapt2 compile"
$BT/aapt2 compile --dir $APP/app/src/main/res -o $OUT/res.zip

echo "[2/6] aapt2 link"
$BT/aapt2 link -o $OUT/base.apk -I $AJAR \
  --manifest $APP/app/src/main/AndroidManifest.xml \
  --java $OUT/gen --min-sdk-version 26 --target-sdk-version 34 \
  --version-code 8 --version-name 1.0.7 \
  $OUT/res.zip

echo "[3/6] javac"
find $APP/app/src/main/java $OUT/gen -name "*.java" > $OUT/sources.txt
javac -encoding UTF-8 -source 17 -target 17 -cp $AJAR -d $OUT/classes @$OUT/sources.txt

echo "[4/6] d8"
$BT/d8 --lib $AJAR --min-api 26 --output $OUT/dex $(find $OUT/classes -name "*.class")

echo "[5/6] package + align"
cd $OUT/dex && zip -q $OUT/base.apk classes.dex
$BT/zipalign -f -p 4 $OUT/base.apk $OUT/aligned.apk

echo "[6/6] sign"
$BT/apksigner sign --ks $APP/keystore/ib-release.jks --ks-pass "pass:$PASS" \
  --ks-key-alias ib --key-pass "pass:$PASS" \
  --out $APP/IB-wenzhou-v1.0.7.apk $OUT/aligned.apk
$BT/apksigner verify --print-certs $APP/IB-wenzhou-v1.0.7.apk | head -3
ls -la $APP/IB-wenzhou-v1.0.7.apk
echo BUILD-OK
