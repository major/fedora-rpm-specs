%bcond optional_tests %{undefined rhel}

Name:		librdkafka
Version:	2.16.0
Release:	%autorelease
Summary:	The Apache Kafka C library

License:	BSD-2-Clause
URL:		https://github.com/confluentinc/librdkafka
Source0:	%{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:	gcc
BuildRequires:	gcc-c++
BuildRequires:	make
BuildRequires:	python3
BuildRequires:	libzstd-devel
BuildRequires:	lz4-devel
BuildRequires:	openssl-devel
BuildRequires:	cyrus-sasl-devel
BuildRequires:	zlib-devel
%if %{with optional_tests}
BuildRequires:	rapidjson-devel
%endif

%description
Librdkafka is a C/C++ library implementation of the Apache Kafka protocol,
containing both Producer and Consumer support.
It was designed with message delivery reliability and high performance in mind,
current figures exceed 800000 messages/second for the producer and 3 million
messages/second for the consumer.

%package	devel
Summary:	The Apache Kafka C library (Development Environment)
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description	devel
librdkafka is a C/C++ library implementation of the Apache Kafka protocol,
containing both Producer and Consumer support.
This package contains headers and libraries required to build applications
using librdkafka.

%prep
%autosetup -p1

%build
# This package has a configure test which uses ASMs, but does not link the
# resultant .o files.  As such the ASM test is always successful, even on
# architectures were the ASM is not valid when compiling with LTO.
#
# -ffat-lto-objects is sufficient to address this issue.  It is the default
# for F33, but is expected to only be enabled for packages that need it in
# F34, so we use it here explicitly
%global _lto_cflags -flto=auto -ffat-lto-objects

# Disable deprecated OpenSSL ENGINE support (not used on Fedora,
# deprecated in OpenSSL 3.x): upstream honours the OPENSSL_NO_ENGINE
# feature macro in src/rdkafka_conf.h, which removes the ENGINE code
# paths and <openssl/engine.h> include entirely.
export CPPFLAGS="${CPPFLAGS:-} -DOPENSSL_NO_ENGINE"

%configure \
    --enable-zlib \
    --enable-zstd \
    --enable-lz4-ext \
    --enable-ssl \
    --enable-gssapi

%make_build

%check
make check

%install
%make_install
find %{buildroot} -name '*.a' -delete
find %{buildroot} -name '*-static.pc' -delete
# LICENSE and LICENSES.txt are installed by make install into %%_docdir,
# but are shipped via %%license instead; remove the %%_docdir copies.
rm -f %{buildroot}%{_docdir}/%{name}/LICENSE \
      %{buildroot}%{_docdir}/%{name}/LICENSES.txt

%files
%{_libdir}/librdkafka.so.*
%{_libdir}/librdkafka++.so.*
%doc README.md CONFIGURATION.md INTRODUCTION.md STATISTICS.md CHANGELOG.md
%license LICENSE LICENSES.txt LICENSE.pycrc LICENSE.snappy

%files devel
%dir %{_includedir}/librdkafka
%{_includedir}/librdkafka/*
%{_libdir}/librdkafka.so
%{_libdir}/librdkafka++.so
%{_libdir}/pkgconfig/rdkafka.pc
%{_libdir}/pkgconfig/rdkafka++.pc


%changelog
%autochangelog
