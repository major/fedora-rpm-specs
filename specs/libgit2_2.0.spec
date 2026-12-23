# libssh2 is not available on RHEL/ELN but is available in EPEL
%bcond libssh2 %[ %{defined fedora} || ( %{defined rhel} && %{defined epel} ) ]

Name:           libgit2_2.0
Version:        2.0.0
Release:        %autorelease
Summary:        C implementation of the Git core methods as a library with a solid API
# libgit2: GPL-2.0-only WITH GCC-exception-2.0
# src/util/fs_path.c:git_fs_path_basename_r: BSD-2-Clause
# src/util/hash/rfc6234: BSD-3-Clause
# src/util/hash/sha1dc: MIT
# deps/clar: ISC (only used by tests)
# deps/llhttp: MIT (not used)
# deps/ntlmclient: MIT (not used)
# deps/pcre2: BSD-3-Clause WITH PCRE2-exception (not used)
# deps/reftable: BSD-3-Clause
# deps/winhttp: LGPL-2.1-or-later (not used)
# deps/xdiff: GPL-2.0-only WITH GCC-exception-2.0 (same terms as libgit2 itself)
# deps/zlib: Zlib (not used)
License:        GPL-2.0-only WITH GCC-exception-2.0 AND BSD-2-Clause AND BSD-3-Clause AND MIT

URL:            https://libgit2.org/
Source:         https://github.com/libgit2/libgit2/archive/v%{version}/libgit2-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  cmake >= 3.5.1
BuildRequires:  ninja-build
BuildRequires:  llhttp-devel
BuildRequires:  krb5-devel
BuildRequires:  libcurl-devel
%if %{with libssh2}
BuildRequires:  libssh2-devel
%endif
BuildRequires:  openssl-devel
BuildRequires:  pcre2-devel
BuildRequires:  python3
BuildRequires:  zlib-devel

Provides:       bundled(libxdiff)

%description
libgit2 is a portable, pure C implementation of the Git core methods
provided as a re-entrant linkable library with a solid API, allowing
you to write native speed custom Git applications in any language
with bindings.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

# explicitly conflict with other libgit2 devel packages
Conflicts:      pkgconfig(libgit2)

%description    devel
This package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -C -p1

# Remove VCS files from examples
find examples -name ".gitignore" -delete -print

# Don't run "online" tests
sed -i '/-sonline/s/^/#/' tests/libgit2/CMakeLists.txt

# Remove bundled libraries (except clar, libxdiff, and reftable)
pushd deps
find . -maxdepth 1 -not -name clar -not -name xdiff -not -name reftable -exec rm -rf {} ';'
popd

%conf
%cmake \
  -GNinja \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DREGEX_BACKEND=pcre2 \
  -DBUILD_CLI=OFF \
  -DUSE_HTTP_PARSER=llhttp \
  -DUSE_SHA1=builtin \
  -DUSE_SHA256=HTTPS \
  -DUSE_HTTPS=OpenSSL \
  -DUSE_NTLMCLIENT=OFF \
  -DUSE_REGEX=pcre2 \
%if %{with libssh2}
  -DUSE_SSH=ON \
%else
  -DUSE_SSH=OFF \
%endif
  %{nil}

%build
%cmake_build

%install
%cmake_install

%check
%ctest

%files
%license COPYING
%{_libdir}/libgit2.so.2.0*

%files devel
%doc AUTHORS docs examples README.md
%{_libdir}/libgit2.so
%{_libdir}/cmake/libgit2/
%{_libdir}/pkgconfig/libgit2.pc
%{_includedir}/git2.h
%{_includedir}/git2/

%changelog
%autochangelog
