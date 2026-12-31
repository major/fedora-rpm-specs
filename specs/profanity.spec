Name:           profanity
Version:        0.20.0
Release:        1%{?dist}
Summary:        A console based XMPP client

License:        GPL-3.0-or-later WITH cryptsetup-OpenSSL-exception
URL:            https://profanity-im.github.io/
Source0:        %{url}/tarballs/%{name}-%{version}.tar.xz

# Removed C plugin support in 0.20.0
Obsoletes:      %{name}-libs < 0.20.0-1
Obsoletes:      %{name}-devel < 0.20.0-1
Obsoletes:      %{name}-doc < 0.20.0-1

BuildRequires:  gcc
BuildRequires:  meson
# Base:
BuildRequires:  libstrophe-devel
BuildRequires:  ncurses-devel
BuildRequires:  glib2-devel
BuildRequires:  libcurl-devel
BuildRequires:  readline-devel
BuildRequires:  sqlite-devel
BuildRequires:  python-unversioned-command
# Optional dependancies for support:
# Desktop notification support
BuildRequires:  libnotify-devel
# Plugins support
BuildRequires:  lua-devel
# OTR support
BuildRequires:  libotr-devel
# PGP support
BuildRequires:  gpgme-devel
# OMEMO support
BuildRequires:  libsignal-protocol-c-devel
# OMEMO support (>= 1.7)
BuildRequires:  libgcrypt-devel
# Support for display OMEMO QR code
BuildRequires:  qrencode-devel
# Spell check support
BuildRequires:  enchant2-devel
# Image loading
BuildRequires:  gdk-pixbuf2-devel
# For tests:
BuildRequires:  libcmocka-devel

%description
Profanity is a console based XMPP client written in C using ncurses
and libstrophe, inspired by Irssi.


%prep
%autosetup

%build
%meson -Dnotifications=enabled \
       -Dplugins=enabled \
       -Dotr=enabled \
       -Dpgp=enabled \
       -Domemo=enabled \
       -Domemo-backend=libsignal \
       -Dtray=enabled \
       -Dgdk-pixbuf=enabled \
       -Domemo-qrcode=enabled \
       -Dspellcheck=enabled \
       -Dtests=true
%meson_build

%install
%meson_install

# Install example config file
cp -a profrc.example %{buildroot}%{_datadir}/%{name}/

%check
%meson_test "unit tests"


%files
%license COPYING LICENSE.txt
%doc CHANGELOG README.md SPONSORS.md SECURITY.md
%{_bindir}/%{name}
%{_mandir}/man1/%{name}.*
%{_mandir}/man1/%{name}-*
%{_datadir}/%{name}/
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
%{_docdir}/profanity/profrc.example
%{_docdir}/profanity/theme_template


%changelog
* Tue Dec 29 2026 Eric Work <work.eric@gmail.com> - 0.20.0-1
- Update to release 0.20.0

* Wed Jul 22 2026 Python Maint <python-maint@redhat.com> - 0.18.0-5
- Rebuilt for Python 3.15.0b4 ABI change

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.18.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 03 2026 Python Maint <python-maint@redhat.com> - 0.18.0-3
- Rebuilt for Python 3.15

* Wed Apr 15 2026 Benson Muite <fed500@fedoraproject.org> - 0.18.0-2
- Indicate correct license

* Wed Apr 15 2026 Benson Muite <fed500@fedoraproject.org> - 0.18.0-1
- Update to release 0.18.0

* Fri Mar 27 2026 Benson Muite <fed500@fedoraproject.org> - 0.17.0-1
- Update to release 0.17.0

* Sat Feb 28 2026 Benson Muite <fed500@fedoraproject.org> - 0.16.0-1
- Update to release 0.16.0

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.15.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Sep 01 2025 Benson Muite <fed500@fedoraproject.org> - 0.15.1-1
- Update to release 0.15.1

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.15.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Jun 03 2025 Python Maint <python-maint@redhat.com> - 0.15.0-2
- Rebuilt for Python 3.14

* Fri May 16 2025 Benson Muite <fed500@fedoraproject.org> - 0.15.0-1
- Update to latest release
- Use docbook

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.14.0-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Mon Jul 29 2024 Miroslav Suchý <msuchy@redhat.com> - 0.14.0-6
- convert license to SPDX

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.14.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Fri Jun 07 2024 Python Maint <python-maint@redhat.com> - 0.14.0-4
- Rebuilt for Python 3.13

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.14.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.14.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Aug 3 2023 Matthieu Saulnier <fantom@fedoraproject.org> - 0.14.0-1
- Update to 0.14.0
- Improve file ownership in doc subpackage
- Minor fix in the doc subpackage (no need to remove rst files)

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.13.1-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Wed Jun 14 2023 Python Maint <python-maint@redhat.com> - 0.13.1-4
- Rebuilt for Python 3.12

* Thu Mar 2 2023 Matthieu Saulnier <fantom@fedoraproject.org> - 0.13.1-3
- Enable displaying OMEMO QRcode support

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.13.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Wed Oct 12 2022 Matthieu Saulnier <fantom@fedoraproject.org> - 0.13.1-1
- Update to 0.13.1
- Enable python plugin support

* Wed Sep 14 2022 Matthieu Saulnier <fantom@fedoraproject.org> - 0.13.0-1
- Update to 0.13.0
- Update SourceURL in spec file
- Remove python plugin support

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.11.1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Mon Jun 13 2022 Python Maint <python-maint@redhat.com> - 0.11.1-3
- Rebuilt for Python 3.11

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.11.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Tue Oct 12 2021 Matthieu Saulnier <fantom@fedoraproject.org> - 0.11.1-1
- Update to 0.11.1

* Wed Aug 25 2021 Matthieu Saulnier <fantom@fedoraproject.org> - 0.11.0-2
- Package Review RHBZ#1995497:
  - Remove useless ldconfig scriptlets
  - Fix Requires tag of the doc subpackage
  - Fix summary and description of lib and devel subpackages
  - Reverse requirements between main package and libs subpackage
  - Move docfiles from libs subpackage to main package

* Mon Aug 09 2021 Matthieu Saulnier <fantom@fedoraproject.org> - 0.11.0-1
- Package Review RHBZ#1995497:
  - Initial packaging
