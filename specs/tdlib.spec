%bcond tests 1

# Upstream does not create Git tags for 1.8.x releases; this commit is a
# stabilized post-1.8.72 snapshot: 18 commits after "Update version to 1.8.72."
# commit 13dc0eb1, including OpenSSL 4.0 and minimum TLS 1.2 fixes.
%global basever 1.8.72
%global commit ba53e6aefe05047ca11c476bfad519c5d580e7d5
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           tdlib
Version:        1.8.72^20261210gitba53e6a
Release:        %autorelease
Summary:        Cross-platform library for building Telegram clients

# TDLib core: BSL-1.0 (LICENSE_1_0.txt)
# Bundled SQLCipher 4.6.1: BSD-3-Clause (sqlite/sqlite/LICENSE)
# Bundled SQLite 3.46.1: blessing (sqlite/sqlite/sqlite3.c)
# td/generate/tl-parser is a build-time code generator only and is neither
# linked into nor shipped by binary packages.
License:        BSL-1.0 AND BSD-3-Clause AND blessing
URL:            https://github.com/tdlib/td
Source0:        %{url}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz

# Fedora-specific, not suitable for upstream: obey Fedora system-wide crypto
# policies by using PROFILE=SYSTEM instead of OpenSSL's hardcoded "DEFAULT"
# cipher list and omitting the hardcoded TLS 1.2 minimum protocol override so
# system policies such as FUTURE/TLSv1.3 remain effective.
Patch0:         tdlib-crypto-policy.patch
# Downstream-only (unsubmitted at https://github.com/tdlib/td), adapted from
# https://src.fedoraproject.org/rpms/tdlib/pull-request/3: install tde2e public
# headers alongside libtde2e.a and tde2e.pc when static libraries are installed.
Patch1:         tdlib-tde2e-install-headers.patch

# TDLib aborts at runtime on big-endian platforms (td/telegram/Td.cpp:448
# "TDLib requires little-endian platform"; tdutils/td/utils/bits.h:51-55),
# so s390x is unsupported (rhbz#2589425).
# 32-bit x86 exhausts virtual address space during linking (leaf package).
ExcludeArch:    %{ix86} s390x

BuildRequires:  cmake >= 3.10
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  gperf
BuildRequires:  ninja-build
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(zlib)

# TDLib statically embeds a custom tdsqlite3-namespaced SQLite 3.46.1
# amalgamation with SQLCipher 4.6.1 codec; see upstream issues #3758 and #3822.
Provides:       bundled(sqlite) = 3.46.1
Provides:       bundled(sqlcipher) = 4.6.1

%description
TDLib (Telegram Database library) is a cross-platform library for
building Telegram clients. It can be easily used from almost any
programming language.

%package devel
Summary:        Development files for %{name}
License:        BSL-1.0
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
# Both tdlib-devel and tde2e-devel install td/e2e public headers; symmetric
# with tde2e-devel declaring Conflicts: tdlib-devel.
Conflicts:      tde2e-devel

%description devel
Development headers, CMake configuration files, pkg-config metadata, and
shared library symbolic links for building applications against %{name}.

%package static
Summary:        Static libraries for %{name}
Requires:       %{name}-devel%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       openssl-devel%{?_isa}
Requires:       zlib-devel%{?_isa}
Provides:       bundled(sqlite) = 3.46.1
Provides:       bundled(sqlcipher) = 4.6.1
# Both tdlib-static and tde2e-devel install libtdutils.a, libtde2e.a,
# tdutils.pc, and tde2e.pc; symmetric with tde2e-devel declaring
# Conflicts: tdlib-static.
Conflicts:      tde2e-devel

%description static
Static libraries, static CMake targets, and static pkg-config metadata
for linking applications against the C++ and internal %{name} libraries.

%prep
%autosetup -n td-%{commit} -p1
cp -p sqlite/sqlite/LICENSE LICENSE_SQLCIPHER.txt

%conf
# Serialize LTO link jobs to prevent OOM on multi-core builders.
%cmake -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_LIBDIR:PATH=%{_lib} \
    -DCMAKE_JOB_POOLS:STRING=link=1 \
    -DCMAKE_JOB_POOL_LINK:STRING=link \
    -DBUILD_TESTING:BOOL=%{?with_tests:ON}%{!?with_tests:OFF} \
    -DTD_ENABLE_JNI:BOOL=OFF \
    -DTD_ENABLE_DOTNET:BOOL=OFF

%build
# Build only the installed library targets, skipping uninstalled tg_cli and
# benchmark executables.
%cmake_build --target tdjson --target tdjson_static

%install
%cmake_install

%if %{with tests}
%check
%cmake_build --target run_all_tests
%ctest
%endif

%files
%license LICENSE_1_0.txt LICENSE_SQLCIPHER.txt
%doc README.md CHANGELOG.md
%{_libdir}/libtdjson.so.%{basever}

%files devel
%{_includedir}/td/
%{_libdir}/libtdjson.so
%dir %{_libdir}/cmake/Td
%{_libdir}/cmake/Td/TdConfig.cmake
%{_libdir}/cmake/Td/TdConfigVersion.cmake
%{_libdir}/cmake/Td/TdTargets*.cmake
%{_libdir}/pkgconfig/tdjson.pc

%files static
%{_libdir}/libtd*.a
%{_libdir}/cmake/Td/TdStaticTargets*.cmake
%{_libdir}/pkgconfig/tdactor.pc
%{_libdir}/pkgconfig/tdapi.pc
%{_libdir}/pkgconfig/tdclient.pc
%{_libdir}/pkgconfig/tdcore.pc
%{_libdir}/pkgconfig/tddb.pc
%{_libdir}/pkgconfig/tde2e.pc
%{_libdir}/pkgconfig/tdjson_private.pc
%{_libdir}/pkgconfig/tdjson_static.pc
%{_libdir}/pkgconfig/tdmtproto.pc
%{_libdir}/pkgconfig/tdnet.pc
%{_libdir}/pkgconfig/tdsqlite.pc
%{_libdir}/pkgconfig/tdutils.pc

%changelog
%autochangelog
