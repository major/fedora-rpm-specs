Name:		fcode-utils
Version:	1.4.0
Release:	%autorelease
Summary:	Utilities for dealing with FCode
# The entire source code is GPL-2.0-only except localvalues/ and documentation/
# which are CPL-1.0 licensed
License:	GPL-2.0-only AND CPL-1.0
URL:		https://www.openfirmware.info/FCODE_suite.html
Source:		https://github.com/openbios/fcode-utils/archive/v%{version}/%{name}-%{version}.tar.gz
# Fix ppc64le FTBFS: detok -V prints a garbage version string because
# print_copyright() calls variadic printf through an incompatible
# non-variadic function pointer (UB).  Submitted upstream:
# https://github.com/openbios/fcode-utils/pull/95
Patch0:		0001-detok-don-t-call-printf-through-an-incompatible-func.patch
# For tests only
BuildRequires:	gcc
BuildRequires:	make
BuildRequires:	tcsh

%description
Utilities for dealing with FCode, a Forth programming language dialect
compliant with ANS Forth.

%prep
%autosetup -p1 -n %{name}-%{version}
install -p -m 0644 detok/README.md README.detok.md
install -p -m 0644 localvalues/README.md README.localvalues.md
install -p -m 0644 macrom/README.md README.macrom.md
install -p -m 0644 romheaders/README.md README.romheaders.md
install -p -m 0644 toke/README.md README.toke.md

%build
%make_build STRIP="/bin/true"

%install
%make_install prefix=%{_prefix}
# Install data-files
mkdir -p $RPM_BUILD_ROOT%{_datadir}/%{name}
cp -a localvalues $RPM_BUILD_ROOT%{_datadir}/%{name}

%check
%make_build tests

%files
%license COPYING
%doc README.md README.detok.md README.localvalues.md README.macrom.md README.romheaders.md README.toke.md documentation
%{_bindir}/detok
%{_bindir}/dump-mac-rom
%{_bindir}/dump-pci-rom
%{_bindir}/macrom
%{_bindir}/romheaders
%{_bindir}/toke
%{_datadir}/%{name}
%{_mandir}/man1/detok.1*
%{_mandir}/man1/dump-mac-rom.1*
%{_mandir}/man1/dump-pci-rom.1*
%{_mandir}/man1/macrom.1*
%{_mandir}/man1/romheaders.1*
%{_mandir}/man1/toke.1*

%changelog
%autochangelog
