Name: libmodsecurity
Version: 3.0.18
Release: %autorelease
Summary: A library that loads/interprets rules written in the ModSecurity SecRules

License: Apache-2.0 AND BSD-3-Clause
URL: https://github.com/owasp-modsecurity/ModSecurity

Source0: https://github.com/owasp-modsecurity/ModSecurity/releases/download/v%{version}/modsecurity-v%{version}.tar.gz
Source1: https://github.com/owasp-modsecurity/ModSecurity/releases/download/v%{version}/modsecurity-v%{version}.tar.gz.asc
# Key 0B2BA1924065B44691202A2AD286E022149F0F6E
Source2: OWASP_ModSecurity.asc

BuildRequires: bison
BuildRequires: flex
BuildRequires: gcc-c++
BuildRequires: git-core
# for gpg verification
BuildRequires: openpgpverify
BuildRequires: make
BuildRequires: pkgconfig(libcurl)
%if 0%{?fedora} || 0%{?rhel} >= 9
BuildRequires: pkgconfig(libmaxminddb)
%else
BuildRequires: pkgconfig(geoip)
%endif
BuildRequires: pkgconfig(libpcre2-8)
BuildRequires: pkgconfig(libxml-2.0)
BuildRequires: pkgconfig(lmdb)
BuildRequires: pkgconfig(yajl)
BuildRequires: ssdeep-devel

# Upstream builds these directly into libmodsecurity. Fedora's system
# libinjection and Mbed TLS packages are on older major versions.
Provides: bundled(libinjection) = 4.0.3
Provides: bundled(mbedtls) = 4.1.0
Provides: bundled(tf-psa-crypto) = 1.1.0

%description
Libmodsecurity is one component of the ModSecurity v3 project.
The library codebase serves as an interface to ModSecurity Connectors
taking in web traffic and applying traditional ModSecurity processing.
In general, it provides the capability to load/interpret rules written
in the ModSecurity SecRules format and apply them to HTTP content provided
by your application via Connectors.


%package devel
Summary: Development files for %{name}
License: Apache-2.0
Requires: %{name}%{?_isa} = %{version}-%{release}

%description devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%package static
Summary: Development files for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}

%description static
The %{name}-static package contains static libraries for developing
applications that use %{name}.



%prep
%{openpgpverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%autosetup -n modsecurity-v%{version} -S git

cp -p others/libinjection/COPYING LICENSE.libinjection
cp -p others/mbedtls/LICENSE LICENSE.mbedtls
cp -p others/mbedtls/tf-psa-crypto/LICENSE LICENSE.tf-psa-crypto


%build
%configure --with-lmdb --with-pcre2 --without-pcre
%make_build


%install
%make_install

# Clean out files that should not be part of the rpm.
find %{buildroot} -name '*.la' -delete

%check
LD_LIBRARY_PATH=%{buildroot}%{_libdir} \
    %{buildroot}%{_bindir}/modsec-rules-check modsecurity.conf-recommended


%files
%doc README.md AUTHORS
%{_libdir}/libmodsecurity.so.3
%{_libdir}/libmodsecurity.so.3.*
%{_bindir}/modsec-rules-check
%license LICENSE LICENSE.libinjection LICENSE.mbedtls LICENSE.tf-psa-crypto

%files devel
%doc README.md AUTHORS
%{_includedir}/modsecurity/
%{_libdir}/libmodsecurity.so
%{_libdir}/pkgconfig/modsecurity.pc
%license LICENSE

%files static
%{_libdir}/libmodsecurity.a
%license LICENSE LICENSE.libinjection LICENSE.mbedtls LICENSE.tf-psa-crypto


%changelog
%autochangelog
