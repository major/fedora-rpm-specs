Summary: The Reliable Event Logging Protocol library
Name: librelp
Version: 2.0.0
Release: %autorelease
License: Apache-2.0
URL: https://www.rsyslog.com/librelp/
Source0: https://download.rsyslog.com/%{name}/%{name}-%{version}.tar.gz

%description
Librelp is an easy to use library for the RELP protocol. RELP (stands
for Reliable Event Logging Protocol) is a general-purpose, extensible
logging protocol.

%package devel
Summary: Development files for the %{name} package
Requires: %{name} = %{version}-%{release}
Requires: pkgconfig
BuildRequires: autoconf
BuildRequires: automake
BuildRequires: libtool
BuildRequires: make
BuildRequires: gnutls-devel >= 3.6.5
BuildRequires: openssl-devel >= 1.1.1

%description devel
Librelp is an easy to use library for the RELP protocol. The
librelp-devel package contains the header files and libraries needed
to develop applications using librelp.

%prep
%autosetup -p1

%build
autoreconf -ivf
%configure --disable-static --enable-tls --enable-tls-openssl
%make_build

%install
%make_install
find %{buildroot} -name '*.la' -delete

%check
make check

%files
%doc AUTHORS ChangeLog NEWS README doc/relp.md
%license COPYING COPYING.ASL20
%{_libdir}/librelp.so.*

%files devel
%{_includedir}/librelp.h
%{_libdir}/librelp.so
%{_libdir}/pkgconfig/relp.pc

%changelog
%autochangelog
