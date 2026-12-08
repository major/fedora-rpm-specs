
# https://github.com/juanfont/headscale
%global goipath github.com/juanfont/headscale

# needed for the way some dependencies work
%global gomodulesmode GO111MODULE=on

%global common_description %{expand:
An open source, self-hosted implementation of the Tailscale control server.}

Name:           headscale
Version:        0.29.8
Release:        2%{?dist}
Summary:        Self-hosted implementation of the Tailscale control server

License:        (MIT OR Apache-2.0) AND (Apache-2.0 OR MIT OR BSD-3-Clause) AND (Apache-2.0 OR BSD-3-Clause) AND BSD-2-Clause AND MIT AND (BSD-3-Clause OR Apache-2.0 OR MIT) AND Apache-2.0 AND MPL-2.0 AND ISC AND 0BSD AND BSD-3-Clause
URL:            https://github.com/juanfont/headscale
# see create-vendor-tarball.sh in this distgit repo
Source0:        headscale-%{version}-vendored.tar.zst
Source1:        headscale.service
Source2:        headscale.tmpfiles
Source3:        headscale.sysusers.conf
Source4:        config.yaml
Source99:       create-vendor-tarball.sh
# vendored golang.org/x/sys v0.49.0 crashes PIE binaries at startup on ppc64le;
# backport of upstream f5cb0306ac0e (fixed in v0.50.0), drop once headscale
# vendors x/sys >= v0.50.0
Patch0:         headscale-x-sys-ppc64x-r12.patch

%if %{defined el8}
ExclusiveArch:  %{golang_arches}
%else
ExclusiveArch:  %{golang_arches_future}
BuildRequires:  go-rpm-macros
%endif

BuildRequires:  git-core
BuildRequires:  systemd-rpm-macros
BuildRequires:  tar

Requires: systemd

# MIT
Provides:       bundled(golang(atomicgo.dev/cursor)) = v0.2.0
# MIT
Provides:       bundled(golang(atomicgo.dev/keyboard)) = v0.2.10
# MIT
Provides:       bundled(golang(atomicgo.dev/schedule)) = v0.1.0
# BSD-3-Clause
Provides:       bundled(golang(filippo.io/edwards25519)) = v1.2.0
# MIT
Provides:       bundled(golang(github.com/arl/statsviz)) = v0.8.0
# MIT
Provides:       bundled(golang(github.com/axiomhq/hyperloglog)) = v0.2.6
# MIT
Provides:       bundled(golang(github.com/beorn7/perks)) = v1.0.1
# MIT
Provides:       bundled(golang(github.com/cenkalti/backoff/v5)) = v5.0.3
# MIT
Provides:       bundled(golang(github.com/cespare/xxhash/v2)) = v2.3.0
# MIT
Provides:       bundled(golang(github.com/chasefleming/elem-go)) = v0.31.0
# MIT
Provides:       bundled(golang(github.com/clipperhouse/uax29/v2)) = v2.7.0
# ISC
Provides:       bundled(golang(github.com/coder/websocket)) = v1.8.15
# Apache-2.0
Provides:       bundled(golang(github.com/containerd/console)) = v1.0.5
# Apache-2.0
Provides:       bundled(golang(github.com/coreos/go-oidc/v3)) = v3.18.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/creachadair/mds)) = v0.31.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/creachadair/msync)) = v0.10.1
# ISC
Provides:       bundled(golang(github.com/davecgh/go-spew)) = v1.1.2~0.20180830191138~d8f796af33cc
# MIT
Provides:       bundled(golang(github.com/dgryski/go-metro)) = v0.0.0~20250106013310~edb8663e5e33
# MIT
Provides:       bundled(golang(github.com/dustin/go-humanize)) = v1.0.1
# MIT
Provides:       bundled(golang(github.com/felixge/fgprof)) = v0.9.5
# BSD-3-Clause
Provides:       bundled(golang(github.com/fsnotify/fsnotify)) = v1.10.1
# MIT
Provides:       bundled(golang(github.com/fxamacker/cbor/v2)) = v2.9.3
# MIT
Provides:       bundled(golang(github.com/gaissmai/bart)) = v0.29.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/glebarez/go-sqlite)) = v1.22.0
# MIT
Provides:       bundled(golang(github.com/glebarez/sqlite)) = v1.11.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/go4org/hashtriemap)) = v0.0.0~20260925222741~44e5305f85d9
# MIT
Provides:       bundled(golang(github.com/go-chi/chi/v5)) = v5.4.0
# MIT
Provides:       bundled(golang(github.com/go-chi/metrics)) = v0.1.1
# BSD-2-Clause
Provides:       bundled(golang(github.com/godbus/dbus/v5)) = v5.2.2
# MIT
Provides:       bundled(golang(github.com/gofrs/uuid/v5)) = v5.4.0
# MIT
Provides:       bundled(golang(github.com/go-gormigrate/gormigrate/v2)) = v2.1.6
# Apache-2.0 OR BSD-3-Clause
Provides:       bundled(golang(github.com/go-jose/go-jose/v3)) = v3.0.5
# Apache-2.0 OR BSD-3-Clause
Provides:       bundled(golang(github.com/go-jose/go-jose/v4)) = v4.1.4
# BSD-3-Clause
Provides:       bundled(golang(github.com/go-json-experiment/json)) = v0.0.0~20260820222146~c27c302e5fc3
# Apache-2.0
Provides:       bundled(golang(github.com/golang/groupcache)) = v0.0.0~20241129210726~2c02b8208cf8
# MIT
Provides:       bundled(golang(github.com/golang-jwt/jwt/v5)) = v5.3.1
# BSD-3-Clause
Provides:       bundled(golang(github.com/golang/protobuf)) = v1.5.4
# Apache-2.0
Provides:       bundled(golang(github.com/google/btree)) = v1.1.3
# BSD-3-Clause
Provides:       bundled(golang(github.com/google/go-cmp)) = v0.7.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/google/go-github)) = v17.0.0+incompatible
# BSD-3-Clause
Provides:       bundled(golang(github.com/google/go-querystring)) = v1.2.0
# Apache-2.0 OR BSD-3-Clause
Provides:       bundled(golang(github.com/google/pprof)) = v0.0.0~20260604005048~7023385849c0
# BSD-3-Clause
Provides:       bundled(golang(github.com/google/uuid)) = v1.6.0
# MIT
Provides:       bundled(golang(github.com/gookit/color)) = v1.6.1
# BSD-2-Clause
Provides:       bundled(golang(github.com/gorilla/websocket)) = v1.5.4~0.20250319132907~e064f32e3674
# MIT
Provides:       bundled(golang(github.com/go-viper/mapstructure/v2)) = v2.5.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/grpc-ecosystem/grpc-gateway/v2)) = v2.29.0
# MPL-2.0
Provides:       bundled(golang(github.com/hashicorp/golang-lru/v2)) = v2.0.8~0.20261012062354~235099c106fc
# MPL-2.0
Provides:       bundled(golang(github.com/hashicorp/go-version)) = v1.9.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/hdevalence/ed25519consensus)) = v0.2.0
# BSD-2-Clause
Provides:       bundled(golang(github.com/huin/goupnp)) = v1.3.0
# MIT
Provides:       bundled(golang(github.com/jackc/pgpassfile)) = v1.0.0
# MIT
Provides:       bundled(golang(github.com/jackc/pgservicefile)) = v0.0.0~20240606120523~5a60cdf6a761
# MIT
Provides:       bundled(golang(github.com/jackc/pgx/v5)) = v5.10.0
# MIT
Provides:       bundled(golang(github.com/jackc/puddle/v2)) = v2.2.2
# MIT
Provides:       bundled(golang(github.com/jagottsicher/termcolor)) = v1.0.2
# MIT
Provides:       bundled(golang(github.com/jinzhu/inflection)) = v1.0.0
# MIT
Provides:       bundled(golang(github.com/jinzhu/now)) = v1.1.5
# MIT
Provides:       bundled(golang(github.com/jsimonetti/rtnetlink)) = v1.4.2
# BSD-2-Clause
Provides:       bundled(golang(github.com/kamstrup/intmap)) = v0.5.2
# BSD-3-Clause OR Apache-2.0 OR MIT
Provides:       bundled(golang(github.com/klauspost/compress)) = v1.20.0
# MIT
Provides:       bundled(golang(github.com/lithammer/fuzzysearch)) = v1.1.8
# MIT
Provides:       bundled(golang(github.com/mattn/go-colorable)) = v0.1.15
# MIT
Provides:       bundled(golang(github.com/mattn/go-isatty)) = v0.0.24
# MIT
Provides:       bundled(golang(github.com/mattn/go-runewidth)) = v0.0.24
# MIT
Provides:       bundled(golang(github.com/mdlayher/netlink)) = v1.11.2
# MIT
Provides:       bundled(golang(github.com/mdlayher/socket)) = v0.7.0
# MIT
Provides:       bundled(golang(github.com/mitchellh/go-ps)) = v1.0.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/munnerz/goautoneg)) = v0.0.0~20191010083416~a7dc8b61c822
# MIT
Provides:       bundled(golang(github.com/oauth2-proxy/mockoidc)) = v0.0.0~20240214162133~caebfff84d25
# MIT
Provides:       bundled(golang(github.com/pelletier/go-toml/v2)) = v2.4.3
# Apache-2.0
Provides:       bundled(golang(github.com/petermattis/goid)) = v0.0.0~20260330135022~df67b199bc81
# MIT
Provides:       bundled(golang(github.com/philip-bui/grpc-zerolog)) = v1.0.1
# Apache-2.0
Provides:       bundled(golang(github.com/pires/go-proxyproto)) = v0.15.0
# BSD-2-Clause
Provides:       bundled(golang(github.com/pkg/profile)) = v1.7.0
# Apache-2.0 OR BSD-3-Clause
Provides:       bundled(golang(github.com/prometheus/client_golang)) = v1.24.1
# Apache-2.0
Provides:       bundled(golang(github.com/prometheus/client_model)) = v0.6.3
# Apache-2.0
Provides:       bundled(golang(github.com/prometheus/common)) = v0.71.0
# Apache-2.0
Provides:       bundled(golang(github.com/prometheus/procfs)) = v0.21.1
# MIT
Provides:       bundled(golang(github.com/pterm/pterm)) = v0.12.83
# Apache-2.0
Provides:       bundled(golang(github.com/puzpuzpuz/xsync/v4)) = v4.5.0
# 0BSD
Provides:       bundled(golang(github.com/realclientip/realclientip-go)) = v1.0.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/remyoudompheng/bigfft)) = v0.0.0~20230129092748~24d4a6f8daec
# MIT
Provides:       bundled(golang(github.com/rs/zerolog)) = v1.35.1
# Apache-2.0
Provides:       bundled(golang(github.com/safchain/ethtool)) = v0.7.0
# MIT
Provides:       bundled(golang(github.com/sagikazarmark/locafero)) = v0.12.0
# MIT
Provides:       bundled(golang(github.com/samber/lo)) = v1.53.0
# Apache-2.0
Provides:       bundled(golang(github.com/sasha-s/go-deadlock)) = v0.3.9
# Apache-2.0
Provides:       bundled(golang(github.com/spf13/afero)) = v1.15.0
# MIT
Provides:       bundled(golang(github.com/spf13/cast)) = v1.10.0
# Apache-2.0
Provides:       bundled(golang(github.com/spf13/cobra)) = v1.10.2
# BSD-3-Clause
Provides:       bundled(golang(github.com/spf13/pflag)) = v1.0.10
# MIT
Provides:       bundled(golang(github.com/spf13/viper)) = v1.21.0
# MIT
Provides:       bundled(golang(github.com/subosito/gotenv)) = v1.6.0
# BSD-3-Clause
Provides:       bundled(golang(github.com/tailscale/hujson)) = v0.0.0~20260727124030~b80ff77dac4f
# BSD-3-Clause
Provides:       bundled(golang(github.com/tailscale/peercred)) = v0.0.0~20250107143737~35a0c7bd7edc
# BSD-3-Clause
Provides:       bundled(golang(github.com/tailscale/setec)) = v0.0.0~20260824224040~f8d7a936837c
# BSD-3-Clause
Provides:       bundled(golang(github.com/tailscale/squibble)) = v0.0.0~20260411062017~141f5d618bc4
# BSD-3-Clause
Provides:       bundled(golang(github.com/tailscale/tailsql)) = v0.0.0~20260522170732~77aec5aabc76
# BSD-3-Clause
Provides:       bundled(golang(github.com/tailscale/web-client-prebuilt)) = v0.0.0~20260917222731~e0ed2d0d0fea
# MIT
Provides:       bundled(golang(github.com/tailscale/wireguard-go)) = v0.0.0~20260928213032~417aef361226
# MIT
Provides:       bundled(golang(github.com/tcnksm/go-latest)) = v0.0.0~20170313132115~e3007ae9052e
# MIT
Provides:       bundled(golang(github.com/x448/float16)) = v0.8.4
# MIT
Provides:       bundled(golang(github.com/xo/terminfo)) = v1.0.0
# Apache-2.0
Provides:       bundled(golang(go4.org/mem)) = v0.0.0~20240501181205~ae6ca9944745
# BSD-3-Clause
Provides:       bundled(golang(go4.org/netipx)) = v0.0.0~20260823151212~3075585bcbeb
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/crypto)) = v0.58.0
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/exp)) = v0.0.0~20260908205506~85c1c2202aba
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/net)) = v0.60.0
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/oauth2)) = v0.37.0
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/sync)) = v0.24.0
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/sys)) = v0.49.0
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/term)) = v0.47.0
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/text)) = v0.43.0
# BSD-3-Clause
Provides:       bundled(golang(golang.org/x/time)) = v0.16.0
# Apache-2.0
Provides:       bundled(golang(google.golang.org/genproto/googleapis/api)) = v0.0.0~20260610212136~7ab31c22f7ad
# Apache-2.0
Provides:       bundled(golang(google.golang.org/genproto/googleapis/rpc)) = v0.0.0~20260526163538~3dc84a4a5aaa
# Apache-2.0
Provides:       bundled(golang(google.golang.org/grpc)) = v1.83.2
# BSD-3-Clause
Provides:       bundled(golang(google.golang.org/protobuf)) = v1.36.12
# MIT OR Apache-2.0
Provides:       bundled(golang(gopkg.in/yaml.v3)) = v3.0.1
# MIT
Provides:       bundled(golang(gorm.io/driver/postgres)) = v1.6.0
# MIT
Provides:       bundled(golang(gorm.io/gorm)) = v1.31.1
# MIT OR Apache-2.0
Provides:       bundled(golang(go.yaml.in/yaml/v3)) = v3.0.5
# Apache-2.0 OR MIT OR BSD-3-Clause
Provides:       bundled(golang(gvisor.dev/gvisor)) = v0.0.0~20260915211658~a6f909f08a72
# BSD-3-Clause
Provides:       bundled(golang(modernc.org/libc)) = v1.72.3
# BSD-3-Clause
Provides:       bundled(golang(modernc.org/mathutil)) = v1.7.1
# BSD-3-Clause
Provides:       bundled(golang(modernc.org/memory)) = v1.11.0
# BSD-3-Clause
Provides:       bundled(golang(modernc.org/sqlite)) = v1.52.0
# BSD-3-Clause OR Apache-2.0 OR MIT
Provides:       bundled(golang(tailscale.com)) = v1.104.4

%description %{common_description}


%prep
%autosetup -p1 -n %{name}-%{version}
# this is the same as %%goprep
mkdir -p src/$(dirname %{goipath})
ln -s $PWD src/%{goipath}


%build
# currently setting the version and commit hash via ldflags does
# not look functional. So we patch the values in via bash/sed for now.

DATE_FMT="+%%Y-%%m-%%dT%%H:%%M:%%SZ"
BUILD_DATE=$(date -u -d "@${SOURCE_DATE_EPOCH}" "${DATE_FMT}" 2>/dev/null || date -u -r "${SOURCE_DATE_EPOCH}" "${DATE_FMT}" 2>/dev/null || date -u "${DATE_FMT}")

version_file="hscontrol/types/version.go"

# Using -E for extended regex (so we don't have to escape parentheses)
sed -i.bak -E \
    -e "s|(Version:[[:space:]]+)\"dev\"|\1\"%{version}\"|g" \
    -e "s|(Commit:[[:space:]]+)\"unknown\"|\1\"v%{version}\"|g" \
    -e "s|(BuildTime:[[:space:]]+)\"unknown\"|\1\"${BUILD_DATE}\"|g" \
    "${version_file}"

diff -urN "${version_file}"{.bak,} ||:
rm -f "${version_file}.bak"

# non-functional ldflags to set version/build time
# Capture current time in ISO 8601 format
#export BUILD_TIME=$(date -u +%%Y-%%m-%%dT%%H:%%M:%%SZ)
#export LDFLAGS="-X %{goipath}/cmd/headscale/cli.Version=v%{version} \
#                -X %{goipath}/hscontrol/types.BuildTime=${BUILD_TIME}"
%gobuild -o bin/%{name} %{goipath}/cmd/%{name}


%install
install -m 0755 -vd                     %{buildroot}%{_bindir}
install -m 0755 -vp bin/* %{buildroot}%{_bindir}/
install -p -D -m 0644 %{SOURCE2} %{buildroot}%{_tmpfilesdir}/%{name}.conf
install -d -m 0755 %{buildroot}/run/%{name}/
install -p -D -m 0644 %{SOURCE3} %{buildroot}%{_sysusersdir}/headscale.sysusers.conf
install -p -D -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/%{name}.service
install -p -d -m 0755 %{buildroot}%{_sharedstatedir}/headscale/
install -p -D -m 0644 %{SOURCE4} %{buildroot}%{_sysconfdir}/headscale/config.yaml


%check
# ensure that the version was embedded correctly
./bin/headscale version | grep -q "version %{version}" && \
./bin/headscale version | grep -q "commit: v%{version}" || exit 1

# unit tests only: the integration tests (./integration/... and their
# ./cmd/hi runner) need Docker, which the buildroot doesn't have.
# Older go-rpm-macros (EL9) parse %%gotest's arguments as rpm options, so
# nothing starting with "-" may appear in them: the timeout goes in GOFLAGS
# and the package list in a shell variable.
export GOFLAGS="${GOFLAGS:+$GOFLAGS }-timeout=30m"
pkgs=$(go list ./... | grep -vE '/integration(/|$)|/cmd/hi$')
%gotest $pkgs

%if 0%{?rhel}
%pre
%sysusers_create_compat %{SOURCE3}
%endif


%post
%systemd_post headscale.service


%preun
%systemd_preun headscale.service


%postun
%systemd_postun_with_restart headscale.service


%files
%license LICENSE
%doc docs/ README.md CHANGELOG.md
%{_bindir}/headscale
%{_tmpfilesdir}/%{name}.conf
%{_sysusersdir}/%{name}.sysusers.conf
%{_unitdir}/%{name}.service
%dir %attr(0755,headscale,headscale) %{_sharedstatedir}/%{name}/
%dir %attr(0755,headscale,headscale) %{_sysconfdir}/%{name}/
%attr(0600,headscale,headscale) %config(noreplace) %{_sysconfdir}/%{name}/config.yaml


%changelog
* Mon Dec 07 2026 Jonathan Wright <jonathan@almalinux.org> - 0.29.8-2
- backport x/sys fix for startup crash on ppc64le
- fix %%gotest invocation with older go-rpm-macros (EL9)

* Mon Dec 07 2026 Jonathan Wright <jonathan@almalinux.org> - 0.29.8-1
- update to 0.29.8
- fixes compatibility with tailscale v1.106+
- limit bundled provides and License to modules linked into the binary
- run unit tests in %%check
- fix CVE-2026-46604 (rhbz#2513504)
- fix CVE-2026-56855 (rhbz#2530571)
- fix CVE-2026-78662 (rhbz#2530845)
- fix CVE-2026-119566 (rhbz#2565110)
- fix CVE-2026-33813, CVE-2026-39821, CVE-2026-46601, CVE-2026-46602,
  CVE-2026-46603, CVE-2026-56851, CVE-2026-56852, CVE-2026-56854,
  CVE-2026-56864, CVE-2026-56865, CVE-2026-78659, CVE-2026-78660,
  CVE-2026-78663, CVE-2026-78669, CVE-2026-84303, CVE-2026-84304,
  CVE-2026-84445, CVE-2026-97032, CVE-2026-111943

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.29.2-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jul 08 2026 Jonathan Wright <jonathan@almalinux.org> - 0.29.2-2
- Fix duplicate key in config.yaml

* Tue Jul 07 2026 Jonathan Wright <jonathan@almalinux.org> - 0.29.2-1
- update to 0.29.2

* Wed Mar 18 2026 Jonathan Wright <jonathan@almalinux.org> - 0.28.0-1
- Update to 0.28.0

* Tue Feb 03 2026 Maxwell G <maxwell@gtmx.me> - 0.26.1-8
- Rebuild for https://fedoraproject.org/wiki/Changes/golang1.26

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.26.1-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Oct 10 2025 Maxwell G <maxwell@gtmx.me> - 0.26.1-6
- Rebuild for golang 1.25.2

* Fri Aug 15 2025 Maxwell G <maxwell@gtmx.me> - 0.26.1-5
- Rebuild for golang-1.25.0

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.26.1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jun 14 2025 Jonathan Wright <jonathan@almalinux.org> - 0.26.1-3
- Set embedded version

* Sat Jun 14 2025 Jonathan Wright <jonathan@almalinux.org> - 0.26.1-2
- Fix user/group creation on f42+
- Lock down config file (0600)

* Thu Jun 12 2025 Jonathan Wright <jonathan@almalinux.org> - 0.26.1-1
- update to 0.26.1
- use zst for source tarball

* Fri Apr 18 2025 jonathanspw <jonathan@almalinux.org> - 0.25.1-1
- update to 0.25.1

* Mon Feb 10 2025 Jonathan Wright <jonathan@almalinux.org> - 0.24.3-1
- update to 0.24.3

* Thu Dec 19 2024 Jonathan Wright <jonathan@almalinux.org> - 0.24.0~BETA2-1
- update to 0.24.0-beta.2
- update spec: remove almost all golang macros

* Thu Dec 19 2024 Jonathan Wright <jonathan@almalinux.org> - 0.23.0-3
- update spec: add complete license information
  add complete provides for vendored rpm
  remove non-vendored conditionals

* Thu Dec 19 2024 Jonathan Wright <jonathan@almalinux.org> - 0.23.0-2
- fix default config for 0.23.0

* Thu Dec 19 2024 Jonathan Wright <jonathan@almalinux.org> - 0.23.0-1
- update to 0.23.0

* Mon Jan 22 2024 Jonathan Wright <jonathan@almalinux.org> - 0.22.3-3
- Update systemd unit to After=network-online.target

* Fri Jul 07 2023 Dusty Mabe <dusty@dustymabe.com> - 0.22.3-2
- Add Requires on systemd

* Fri May 12 2023 Jonathan Wright <jonathan@almalinux.org> - 0.22.3-1
- Update to 0.22.3

* Tue Apr 25 2023 Jonathan Wright <jonathan@almalinux.org> - 0.22.1-2
- Add patch to fix high CPU usage from ACLs

* Thu Apr 20 2023 Jonathan Wright <jonathan@almalinux.org> - 0.22.1-1
- Update to 0.22.1

* Thu Apr 20 2023 Jonathan Wright <jonathan@almalinux.org> - 0.22.0-1
- Update to 0.22.0
- Use vendored source tarball

* Wed Apr 19 2023 Jonathan Wright <jonathan@almalinux.org> - 0.21.0-3
- allow binding of privileged ports

* Wed Apr 19 2023 Jonathan Wright <jonathan@almalinux.org> - 0.21.0-2
- add preferred_username field patch

* Wed Apr 19 2023 Jonathan Wright <jonathan@almalinux.org> - 0.21.0-1
- Initial package build
