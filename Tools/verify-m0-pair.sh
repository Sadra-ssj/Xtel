#!/usr/bin/env bash
# Usage: bash Tools/verify-m0-pair.sh APK_DIRECTORY
set -euo pipefail
root=${1:?supply the directory containing both M0 APKs}
bt="${ANDROID_SDK_ROOT:?}/build-tools/34.0.0"
expected=7cc71ecbfa998db6b9b4d2252921166c9c6919f2d6ab66834ac3ee6d434ef1af
for abi in arm64-v8a armeabi-v7a; do
  apk="$root/Xtel-$abi.apk"
  certs=$("$bt/apksigner" verify --print-certs "$apk")
  actual=$(sed -nE 's/^Signer #[0-9]+ certificate SHA-256 digest: //p' <<< "$certs" | tr 'A-F' 'a-f')
  [[ "$actual" == "$expected" ]] || { echo "Wrong signer: $abi" >&2; exit 1; }
  badging=$("$bt/aapt2" dump badging "$apk")
  grep -q "^package: name='com\.xtel\.app' " <<< "$badging" || { echo "Wrong package: $abi" >&2; exit 1; }
  libs=$(unzip -Z1 "$apk" | awk -F/ '$1 == "lib" && NF == 3 && $3 ~ /\.so$/ {print $2}' | LC_ALL=C sort -u)
  [[ "$libs" == "$abi" ]] || { echo "Wrong or missing native ABI: $abi ($libs)" >&2; exit 1; }
  sha256sum "$apk"
done
