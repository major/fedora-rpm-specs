%global htmldir %{_docdir}/liblognorm/html

Name:		liblognorm
Version:	2.1.1
Release:	%autorelease
Summary:	Fast samples-based log normalization library
License:	LGPL-2.1-or-later AND Apache-2.0
URL:		https://www.liblognorm.com
Source0:	https://www.liblognorm.com/files/download/%{name}-%{version}.tar.gz

BuildRequires:	gcc
BuildRequires:	libfastjson-devel
BuildRequires:	libestr-devel
BuildRequires:	pcre2-devel
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	libtool

Patch0: liblognorm-configure-glitch.patch
# backport of upstream 2a65d43, https://github.com/rsyslog/liblognorm/pull/439
Patch1: liblognorm-2.1.1-doc-ship-missing-rst-files.patch
# backport of upstream 80537df, https://github.com/rsyslog/liblognorm/pull/439
Patch2: liblognorm-2.1.1-tests-static-link-pcre2.patch

%description
Briefly described, liblognorm is a tool to normalize log data.

People who need to take a look at logs often have a common problem. Logs from
different machines (from different vendors) usually have different formats for
their logs. Even if it is the same type of log (e.g. from firewalls), the log
entries are so different, that it is pretty hard to read these. This is where
liblognorm comes into the game. With this tool you can normalize all your logs.
All you need is liblognorm and its dependencies and a sample database that fits
the logs you want to normalize.

%package devel
Summary:	Development tools for programs using liblognorm library
Requires:	%{name}%{?_isa} = %{version}-%{release}
Requires:	libfastjson-devel%{?_isa}
Requires:	libestr-devel%{?_isa}

%description devel
The liblognorm-devel package includes header files, libraries necessary for
developing programs which use liblognorm library.

%package doc
Summary: HTML documentation for liblognorm
BuildArch: noarch
BuildRequires: python3-sphinx
BuildRequires: make

%description doc
This sub-package contains documentation for liblognorm in a HTML form.

%package utils
Summary:	Lognormalizer utility for normalizing log files
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description utils
The lognormalizer is the core of liblognorm, it is a utility for normalizing
log files.

%prep
%setup -q

%patch -P 0 -p1 -b .configure-glitch
%patch -P 1 -p1 -b .doc-ship-missing-rst
%patch -P 2 -p1 -b .tests-static-link

%build
autoreconf --verbose --force --install
%configure --enable-regexp --enable-docs --docdir=%{htmldir} --includedir=%{_includedir}/%{name}/

%install
%make_install INSTALL="install -p"
rm -f %{buildroot}%{_libdir}/*.a
find %{buildroot} -name '*.la' -delete
rm %{buildroot}%{htmldir}/{objects.inv,.buildinfo}

%check
make check

%files
%license COPYING COPYING.ASL20
%doc AUTHORS ChangeLog README
%exclude %{htmldir}

%{_libdir}/liblognorm.so.*

%files devel
%{_libdir}/liblognorm.so
%{_includedir}/liblognorm/
%{_libdir}/pkgconfig/lognorm.pc

%files doc
%doc %{htmldir}

%files utils
%{_bindir}/lognormalizer


%changelog
%autochangelog
