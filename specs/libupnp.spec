Version: 22.4.1
Summary: Universal Plug and Play (UPnP) SDK
Name: libupnp
Release: 1%{?dist}
License: BSD-3-Clause AND ISC AND MIT
URL: https://github.com/pupnp/pupnp
Source: %{url}/archive/release-%{version}/%{name}-%{version}.tar.gz

BuildRequires: gcc-c++
BuildRequires: make
BuildRequires: cmake


%description
The Universal Plug and Play (UPnP) SDK for Linux provides 
support for building UPnP-compliant control points, devices, 
and bridges on Linux.

%package devel
Summary: Include files needed for development with libupnp
Requires: libupnp%{?_isa} = %{version}-%{release}

%description devel
The libupnp-devel package contains the files necessary for development with
the UPnP SDK libraries.

%prep
%autosetup -p1 -n pupnp-release-%{version}


%build
%cmake
%cmake_build

%install
%cmake_install

%files
%license COPYING
%doc THANKS
%{_libdir}/libixml.so.22*
%{_libdir}/libupnp.so.22*
%{_bindir}/tv_combo
%{_bindir}/tv_ctrlpt
%{_bindir}/tv_device
%{_datadir}/upnp/

%files devel
%{_includedir}/upnp/
%{_libdir}/libixml.so
%{_libdir}/libupnp.so
%{_libdir}/pkgconfig/libupnp.pc
%{_libdir}/cmake/UPNP/
%{_libdir}/libixml.a
%{_libdir}/libupnp.a


%changelog
* Tue Dec 15 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.4.1-1
- 22.4.1

* Thu Dec 10 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.4.0-1
- 22.4.0

* Wed Dec 02 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.3.0-1
- 22.3.0

* Mon Nov 30 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.2.7-1
- 22.2.7

* Sun Nov 29 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.2.6-1
- 22.2.6

* Thu Nov 19 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.2.4-1
- 22.2.4

* Tue Nov 10 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.2.2-1
- 22.2.2

* Fri Nov 06 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.2.1-1
- 22.2.1

* Wed Nov 04 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.2.0-1
- 22.2.0

* Fri Oct 30 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.10-1
- 22.1.10

* Wed Oct 28 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.9-1
- 22.1.9

* Thu Oct 01 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.8-1
- 22.1.8

* Tue Sep 29 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.7-1
- 22.1.7

* Sun Sep 27 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.6-1
- 22.1.6

* Fri Sep 25 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.5-1
- 22.1.5

* Fri Sep 25 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.4-1
- 22.1.4

* Thu Sep 24 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.3-1
- 22.1.3

* Wed Sep 23 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.2-1
- 22.1.2

* Tue Sep 22 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.1-1
- 22.1.1

* Mon Sep 14 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.1.0-1
- 22.1.0

* Thu Aug 13 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.0.6-1
- 22.0.6

* Wed Jul 22 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.0.4-3
- Ship .a files to resolve bz 2506210

* Tue Jul 21 2026 Gwyn Ciesla <gwync@protonmail.com> - 22.0.4-2
- 22.0.4

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jun 19 2026 Gwyn Ciesla <gwync@protonmail.com> - 2.0.2-1
- 2.0.2

* Thu Apr 23 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.18.5-1
- 1.18.5

* Sat Mar 28 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.18.4-1
- 1.18.4

* Tue Mar 17 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.18.3-1
- 1.18.3

* Tue Mar 10 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.18.2-1
- 1.18.2

* Wed Mar 04 2026 Simone Caronni <negativo17@gmail.com> - 1.18.1-2
- Update license.
- Trim changelog.
- Drop ldconfig scriptlets.

* Tue Mar 03 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.18.1-1
- 1.18.1

* Tue Feb 10 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.18.0-1
- 1.18.0

* Tue Feb 10 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.14.30-1
- 1.14.30

* Mon Feb 09 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.14.29-1
- 1.14.29

* Fri Feb 06 2026 Gwyn Ciesla <gwync@protonmail.com> - 1.14.26-1
- 1.14.26

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.14.25-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Sep 22 2025 Gwyn Ciesla <gwync@protonmail.com> - 1.14.25-1
- 1.14.25

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.14.24-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Thu Jun 12 2025 Gwyn Ciesla <gwync@protonmail.com> - 1.14.24-1
- 1.14.24

* Sat Jun 07 2025 Gwyn Ciesla <gwync@protonmail.com> - 1.14.23-1
- 1.14.23

* Tue Jun 03 2025 Gwyn Ciesla <gwync@protonmail.com> - 1.14.22-1
- 1.14.22

* Fri Jan 17 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.14.20-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild
