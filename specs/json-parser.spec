# Upstream has not tagged a release since 2014; the snapshot has memory-safety fixes
%global commit 9d50ae5ea2cdeef3b75146c621ec7b26e2e3642f
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global commitdate 20260919

Name:		json-parser
Version:	1.1.0^%{commitdate}git%{shortcommit}
Release:	%autorelease
Summary:	Very low footprint JSON parser written in portable ANSI C

License:	BSD-2-Clause
URL:		https://github.com/json-parser/json-parser
Source0:	%{url}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz

BuildRequires:	gcc
BuildRequires:	automake
BuildRequires:	make

%description
Very low footprint JSON parser written in portable ANSI C

%package	devel
Summary:	Files needed to develop applications with Very low footprint JSON parser
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description devel
Files needed to develop applications with Very low footprint JSON parser

%prep
%autosetup -n %{name}-%{commit}

%conf
autoreconf -vfi
%configure

%build
# Build only the shared library, the static one is not shipped
%make_build libjsonparser.so

%install
make install-shared DESTDIR=%{buildroot}

%check
# Test the installed library
gcc %{build_cflags} -I. tests/test.c -o json-test %{build_ldflags} -L%{buildroot}%{_libdir} -ljsonparser -lm
gcc %{build_cflags} -I. tests/overflow.c -o json-overflow %{build_ldflags} -lm
./json-overflow
cd tests
LD_LIBRARY_PATH=%{buildroot}%{_libdir} ../json-test

%files
%license LICENSE
%doc README.md AUTHORS
%{_libdir}/libjsonparser.so.1.1{,.*}

%files devel
%{_libdir}/libjsonparser.so
%{_includedir}/%{name}/
%{_libdir}/pkgconfig/%{name}.pc

%changelog
%autochangelog
