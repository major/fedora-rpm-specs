%global version_base 4.9.3
%dnl %global version_pre beta.1
%dnl %global gitnum 1
%dnl %global githash b82d0fcbcc44eb259cf2209b04f7a41c1f324e27
%dnl %global githashshort %{lua:print(string.sub(rpm.expand('%{githash}'), 1, 11))}

# Interactive tests driven through tmux (tests/checks/tmux-*.fish) are timing-sensitive
# and flaky on slow builders (e.g. tmux-abbr.fish on s390x); enable with --with tmux_tests
%bcond_with tmux_tests

# For forked pcre2 crate that includes https://github.com/BurntSushi/rust-pcre2/pull/38
%global rust_pcre2_fish_tag 0.2.9-utf32

Name:           fish
Version:        %{version_base}%{?version_pre:~%{version_pre}}%{?gitnum:^git%{gitnum}.%{githashshort}}
Release:        %autorelease
Summary:        Friendly interactive shell
# Non-code licenses, see also doc_src/license.rst
# MIT
#   - share/completions/grunt.fish
#   - share/tools/web_config/js/alpine.js
# PSF-2.0
#   - doc_src/python_docs_theme/ (templates/CSS in the HTML docs)
# Code licenses (from %%{cargo_license_summary}), see LICENSE.dependencies for a full breakdown
# (MIT OR Apache-2.0) AND Unicode-3.0
# (MIT OR Apache-2.0) AND Unicode-DFS-2016
# Apache-2.0
# Apache-2.0 OR GPL-2.0-only
# Apache-2.0 OR MIT
# Apache-2.0 OR MIT OR Zlib
# CC0-1.0
# GPL-2.0-only AND LGPL-2.0-or-later AND MIT AND PSF-2.0
# MIT
# MIT OR Apache-2.0
# Unicode-3.0
# Unlicense OR MIT
# Zlib
# The OR expressions above are all satisfied by licenses already required on their own
License:        GPL-2.0-only AND LGPL-2.0-or-later AND MIT AND PSF-2.0 AND Apache-2.0 AND CC0-1.0 AND Unicode-3.0 AND Unicode-DFS-2016 AND Zlib
URL:            https://fishshell.com
%if %{undefined gitnum}
Source0:        https://github.com/fish-shell/fish-shell/releases/download/%{version}/%{name}-%{version}.tar.xz
Source1:        https://github.com/fish-shell/fish-shell/releases/download/%{version}/%{name}-%{version}.tar.xz.asc
Source2:        https://github.com/krobelus.gpg
%else
Source0:        https://github.com/fish-shell/fish-shell/archive/%{githash}/%{name}-%{githash}.tar.gz
%endif

# For forked pcre2 crate that includes https://github.com/BurntSushi/rust-pcre2/pull/38
Source10:       https://github.com/fish-shell/rust-pcre2/archive/%{rust_pcre2_fish_tag}/rust-pcre2-%{rust_pcre2_fish_tag}.tar.gz

# Backports from upstream (0001~500)
## https://github.com/fish-shell/fish-shell/commit/47a87198f27c0087f12b753477ba6a7c87447461
## tmux completions break under non-UTF-8 locales (caught by check-completions once tmux is installed)
Patch0001:      0001-completions-tmux-pass-u-flag-to-fix-parsing-when-locale.patch

# Proposed upstream (501~1000)

# Downstream-only (1001+)
Patch1001:      1001-cargo-Use-internal-copy-of-rust-pcre2-instead-of-fet.patch
Patch1002:      1002-cmake-Use-rpm-profile-for-RelWithDebInfo.patch
Patch1003:      1003-cargo-Drop-unneeded-dependency-on-unix_path.patch
Patch1004:      1004-cargo-Use-packaged-fluent-and-drop-fluent-ftl-tools-.patch

# Patches for bundled dependencies (10000+)
## For forked pcre2 crate that includes https://github.com/BurntSushi/rust-pcre2/pull/38
Patch10001:     10001-rust-pcre2-cargo-Drop-workspace-definition.patch
## For hopefully avoiding timeouts for tests on ppc64le and s390x
Patch10002:     10002-tests-Raise-the-default-timeout-for-pexpect-tests.patch


BuildRequires:  cargo
BuildRequires:  cargo-rpm-macros
BuildRequires:  cmake >= 3.15
BuildRequires:  ninja-build
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  git-core
BuildRequires:  pcre2-devel
BuildRequires:  openpgpverify
BuildRequires:  python3-devel
BuildRequires:  python3-pexpect
BuildRequires:  procps-ng
BuildRequires:  rust
BuildRequires:  glibc-langpack-en
BuildRequires:  /usr/bin/sphinx-build
%if %{with tmux_tests}
# Enables the interactive tests (tests/checks/tmux-*.fish), skipped otherwise
BuildRequires:  tmux
%endif

# fish_config and fish_update_completions run Python helpers, which are now
# embedded in the binary instead of being installed as files
Requires:       python3

# tab completion wants man-db
Recommends:     man-db
Recommends:     man-pages
Recommends:     groff-base

# For the webconfig interface (share/tools/web_config/js/alpine.js, embedded in the binary)
Provides:       bundled(js-alpine) = 3.11.1

# For forked pcre2 crate that includes https://github.com/BurntSushi/rust-pcre2/pull/38
Provides:       bundled(crate(pcre2)) = 0.2.9
Provides:       bundled(crate(pcre2-sys)) = 0.2.9

# crates/widecharwidth, generated from https://github.com/ridiculousfish/widecharwidth
# (no releases; generate.py from commit 55fd0df, Unicode 17.0.0)
Provides:       bundled(widecharwidth) = 0^20250911git55fd0df

%description
fish is a fully-equipped command line shell (like bash or zsh) that is
smart and user-friendly. fish supports powerful features like syntax
highlighting, autosuggestions, and tab completions that just work, with
nothing to learn or configure.

%prep
%if %{undefined gitnum}
%{openpgpverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%endif
%autosetup -N %{?gitnum:-n fish-shell-%{githash}}

# For forked pcre2 crate that includes https://github.com/BurntSushi/rust-pcre2/pull/38
mkdir -p ./third-party-forks/rust-pcre2
tar -C ./third-party-forks/rust-pcre2 --strip-components=1 -xf %{SOURCE10}
# Make sure the system pcre2 is used, never the bundled PCRE2 C sources
rm -r third-party-forks/rust-pcre2/pcre2-sys/upstream

%autopatch -p1

%if %{defined gitnum}
echo "%{version}" > version
%endif

# Do horrible things in our quest to have fish work properly
mv .cargo/config.toml fishshell-cargo-config.toml
%cargo_prep
cat fishshell-cargo-config.toml >> .cargo/config.toml


%generate_buildrequires
%cargo_generate_buildrequires -t


%conf
%cmake -GNinja -DCMAKE_BUILD_TYPE=RelWithDebInfo \
    -DWITH_DOCS=ON \
    -DCMAKE_INSTALL_SYSCONFDIR=%{_sysconfdir} \
    -Dextra_completionsdir=%{_datadir}/%{name}/vendor_completions.d \
    -Dextra_functionsdir=%{_datadir}/%{name}/vendor_functions.d \
    -Dextra_confdir=%{_datadir}/%{name}/vendor_conf.d


%build
export CARGO_NET_OFFLINE=true

# Cargo doesn't create this directory
mkdir -p %{_vpath_builddir}

%cmake_build

# Get Rust licensing data
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies


%install
%cmake_install

# Install docs from tarball root
cp -a README.rst %{buildroot}%{_pkgdocdir}
cp -a CONTRIBUTING.rst %{buildroot}%{_pkgdocdir}

# Drop Sphinx build leftovers
rm -rf %{buildroot}%{_pkgdocdir}/.buildinfo %{buildroot}%{_pkgdocdir}/_sources


%check
# Skip all super-flaky tests because I have no patience anymore...
export CI=1
%cmake_build --target fish_run_tests


%post
if [ "$1" = 1 ]; then
  if [ ! -f %{_sysconfdir}/shells ] ; then
    echo "%{_bindir}/fish" > %{_sysconfdir}/shells
    echo "/bin/fish" >> %{_sysconfdir}/shells
  else
    grep -q "^%{_bindir}/fish$" %{_sysconfdir}/shells || echo "%{_bindir}/fish" >> %{_sysconfdir}/shells
    grep -q "^/bin/fish$" %{_sysconfdir}/shells || echo "/bin/fish" >> %{_sysconfdir}/shells
  fi
fi

%postun
if [ "$1" = 0 ] && [ -f %{_sysconfdir}/shells ] ; then
  sed -i '\!^%{_bindir}/fish$!d' %{_sysconfdir}/shells
  sed -i '\!^/bin/fish$!d' %{_sysconfdir}/shells
fi


%files
%license COPYING
%license LICENSE.dependencies
%{_mandir}/man1/fish*.1*
%{_bindir}/fish*
%config(noreplace) %{_sysconfdir}/fish/
%{_datadir}/fish/
%{_datadir}/pkgconfig/fish.pc
%{_pkgdocdir}


%changelog
%autochangelog
