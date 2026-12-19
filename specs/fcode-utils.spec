Name:		fcode-utils
Version:	1.1.0
Release:	%autorelease
Summary:	Utilities for dealing with FCode
# The entire source code is GPL-2.0-only except localvalues/ and documentation/
# which are CPL-1.0 licensed
License:	GPL-2.0-only AND CPL-1.0
URL:		http://www.openfirmware.info/FCODE_suite
Source:		https://github.com/openbios/fcode-utils/archive/v%{version}/%{name}-%{version}.tar.gz
# For tests only
BuildRequires:	gcc
BuildRequires:	make
BuildRequires:	tcsh

%description
Utilities for dealing with FCode, a Forth programming language dialect
compliant with ANS Forth.

%prep
%autosetup -p1 -n %{name}-%{version}
install -p -m 0644 detok/README README.detok
install -p -m 0644 toke/README README.toke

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
%doc README README.detok README.toke documentation
%{_bindir}/detok
%{_bindir}/romheaders
%{_bindir}/toke
%{_datadir}/%{name}
%{_mandir}/man1/detok.1*
%{_mandir}/man1/romheaders.1*
%{_mandir}/man1/toke.1*

%changelog
%autochangelog
