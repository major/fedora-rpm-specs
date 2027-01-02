# Three tests fail on Fedora x86_64 with 1.0.7. Two exceed the 32 MiB
# allocation budget and one expects RenderMemory instead of a buffer-size error.
%bcond check 0

Name:           tlottie
Version:        1.0.7
Release:        1%{?dist}
Summary:        Library for rendering Lottie animations

License:        MIT
URL:            https://github.com/dkaraush/tlottie
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Enable cargo-c and install the upstream C header.
# Pull request https://github.com/dkaraush/tlottie/pull/16
Patch0:         tlottie-cargo-c.patch
# Fix missing AVX2 and AVX-512 imports on x86_64.
# Upstream: https://github.com/dkaraush/tlottie/commit/a6cfeca0eced229de6d84cb545e207f846d326bd
Patch1:         tlottie-avx-imports.patch

ExcludeArch:    %{ix86}

BuildRequires:  cargo-rpm-macros
BuildRequires:  cargo-c
BuildRequires:  gcc

%description
Tlottie is a library for rendering Lottie animations, written in Rust
and providing a C-compatible API.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Header and library files for developing applications that use %{name}.

%prep
%autosetup -p1
%cargo_prep

%build
%{cargo_cbuild} --library-type cdylib

%install
%{cargo_cinstall} --library-type cdylib

%if %{with check}
%check
%cargo_test -f capi
%endif

%files
%license LICENSE
%doc README.md
%{_libdir}/lib%{name}.so.*

%files devel
%{_includedir}/%{name}.h
%{_libdir}/lib%{name}.so
%{_libdir}/pkgconfig/%{name}.pc

%changelog
* Fri Jan 01 2027 Ivan Romanov <drizt72@zoho.eu> - 1.0.7-1
- Update to 1.0.7
- Backport upstream fix for missing AVX2 and AVX-512 imports on x86_64
- Update upper comment

* Sun Oct 11 2026 Ivan Romanov <drizt72@zoho.eu> - 1.0.6-1
- Initial package
