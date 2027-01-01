#!/bin/sh
# Run inside an isolated staging directory after archive verification.
set -eu
stage=$PWD
out=$stage/product
mkdir -p "$out/bin" "$out/bin/lib" "$out/toolchain" source renderer
tar -xzf compiler.tar.gz -C "$out/toolchain" --no-same-owner
tar -xzf source.tar.gz -C source --strip-components=1 --no-same-owner
unzip -q renderer.zip 'include/*' 'lib/libwgpu_native.so' -d renderer
cp renderer/lib/libwgpu_native.so "$out/bin/lib/"
ln -s ../toolchain/blood "$out/bin/blood"
ln -s ../toolchain/blood-dev "$out/bin/blood-dev"
# Mark the unpacked source as the work root even inside another checkout.
mkdir source/.git
cat > "$stage/wgpu-clang" <<'CC'
#!/bin/sh
prefix=${0%/*}/renderer
exec clang --sysroot=/ --gcc-toolchain=/usr -DUI_LINUX_HAS_WGPU=1 \
  -I"$prefix/include" -L"$prefix/lib" '-Wl,-rpath,$ORIGIN/lib' "$@"
CC
chmod 700 "$stage/wgpu-clang"
export BLOOD_CC="$stage/wgpu-clang" BLOOD_CPU=generic BLOOD_CALLS=off
export BLOOD_CACHE_DIR="$stage/cache" XDG_CACHE_HOME="$stage/cache"
cd source
for app in blood-tools bgrep bfd bawk bjq bdu bwc bsed bsort bdiff bbat bfzf \
    bbench blood-loc blood-sd bpm bcsv bhash bmd bproto bsqlite btoml bterm; do
    case "$app" in
        bawk) entry=bawk2 ;;
        bsqlite) entry=bsqlitecli ;;
        blood-tools) entry=blood_tools ;;
        blood-sd) entry=blood_sd ;;
        blood-loc) entry=blood_loc ;;
        *) entry=$app ;;
    esac
    "$out/toolchain/blood" --db "$stage/db" build "$entry.main" -o "$out/bin/$app"
done
