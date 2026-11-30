#!/usr/bin/env bash
# Build and smoke-test nginx inside the mounted repository.
# The workflow mounts the repo at /data and sets TARGET to el7, el8, el9,
# oe2003, oe2203, or oe2403.
set -euo pipefail

cd /data

case ${TARGET:-} in
  el7|el8|el9|oe2003|oe2203|oe2403) ;;
  *)
    echo "TARGET must be el7, el8, el9, oe2003, oe2203, or oe2403" >&2
    exit 1
    ;;
esac

if [[ -f /etc/yum.repos.d/CentOS-Base.repo ]]; then
  sed -i 's/mirrorlist/#mirrorlist/g' /etc/yum.repos.d/CentOS-*.repo
  sed -i 's|#baseurl=http://mirror.centos.org|baseurl=http://vault.centos.org|g' /etc/yum.repos.d/CentOS-*.repo
fi

if command -v dnf >/dev/null 2>&1; then
  pm=dnf
else
  pm=yum
fi

# Rocky 8 images can ship an older BaseOS than AppStream; update first so
# gcc/rpm-build deps such as libgcc resolve. curl is not needed here because
# sources are already pulled on the runner (and curl conflicts with curl-minimal).
case $TARGET in
  el7)
    $pm install -y gcc make rpm-build redhat-rpm-config openssl-devel pcre-devel zlib-devel systemd cpio
    ;;
  el8|el9)
    $pm -y update
    $pm install -y gcc make rpm-build redhat-rpm-config openssl-devel pcre2-devel zlib-devel systemd-rpm-macros cpio
    ;;
  oe2003|oe2203|oe2403)
    $pm -y update
    $pm install -y gcc make rpm-build openssl-devel pcre2-devel zlib-devel cpio
    ;;
esac

./compile.sh "$TARGET"

mapfile -t binary_rpms < <(find output -type f -name 'nginx-[0-9]*.rpm' ! -name '*.src.rpm' | sort)
if [[ ${#binary_rpms[@]} -eq 0 ]]; then
  echo "No binary nginx RPM in output/" >&2
  exit 1
fi
./tests/smoke.sh "${binary_rpms[0]}"
