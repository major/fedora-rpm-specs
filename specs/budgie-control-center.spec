%global glib2_version 2.64
%global gnome_online_accounts_version 3.44.0
%global gnome_stack 42.0
%global gtk3_version 3.24
%global polkit_version 0.105
%global upower_version 0.99.8
%global vala_version 0.52.5
%global rdnn_name org.buddiesofbudgie.controlcenter

%{!?version_no_tilde: %define version_no_tilde %{shrink:%(echo '%{version}' | tr '~' '-')}}

Name:          budgie-control-center
Version:       2.1.3
Release:       4%{?dist}
Summary:       A fork of GNOME Control Center for the Budgie 10 Series

# GPL-2.0-or-later: the entire project
# GPL-3.0-or-later:
# - panels/applications/*
# - panels/background/bg-recent-source.{c,h}
# - panels/background/cc-background-{chooser,preview}.{c,h}
# - panels/common/cc-list-row.{c,h}
# - panels/common/cc-permission-infobar.{c,h}
# - panels/multitasking/cc-multitasking-row.{c,h}
# - panels/network/cc-qr-code.{c,h}
# - panels/network/cc-wifi-hotspot-dialog.{c,h}
# - panels/power/cc-power-profile-{info-,}row.{c,h}
# - panels/printers/pp-job-row.{c,h}
# - panels/wwan/*
# LGPL-2.0-or-later:
# - panels/notifications/cc-app-notifications-dialog.{c,h}
# - panels/notifications/cc-notifications-panel.{c,h}
# - panels/online-accounts/cc-online-accounts-panel.{c,h}
# LGPL-2.1-or-later:
# - panels/thunderbolt/*
# LGPL-3.0-or-later:
# - panels/sharing/cc-tls-certificate.{c,h}
# LicenseRef-Fedora-Public-Domain:
# - panels/datetime/backward
# Files with inconsistent license statements (GPL or LGPL?):
# - panels/universal-access/*
License:       GPL-2.0-or-later AND GPL-3.0-or-later AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND LicenseRef-Fedora-Public-Domain
URL:           https://github.com/BuddiesOfBudgie/budgie-control-center
Source0:       %{url}/releases/download/v%{version_no_tilde}/budgie-control-center-%{version_no_tilde}.tar.xz
Source1:       introduction.list
Patch0:        0001-fix-resolve-runtime-criticals-and-warnings-across-sh.patch

# See https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:   %{ix86}

BuildRequires:  chrpath
BuildRequires:  cups-devel
BuildRequires:  desktop-file-utils
BuildRequires:  docbook-style-xsl libxslt
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  libappstream-glib
BuildRequires:  meson
BuildRequires:  pkgconfig(accountsservice)
BuildRequires:  pkgconfig(colord-gtk)
BuildRequires:  pkgconfig(gcr-3)
BuildRequires:  pkgconfig(gdk-pixbuf-2.0)
BuildRequires:  pkgconfig(gnome-desktop-3.0) >= %{gnome_stack}
BuildRequires:  pkgconfig(gnome-settings-daemon) >= %{gnome_stack}
BuildRequires:  pkgconfig(gio-2.0) >= %{glib2_version}
BuildRequires:  pkgconfig(grilo-0.3)
BuildRequires:  pkgconfig(gsettings-desktop-schemas) >= %{gnome_stack}
BuildRequires:  pkgconfig(gsound)
BuildRequires:  pkgconfig(gtk+-3.0) >= %{gtk3_version}
BuildRequires:  pkgconfig(gudev-1.0)
BuildRequires:  pkgconfig(ibus-1.0)
BuildRequires:  pkgconfig(libcanberra-gtk3)
BuildRequires:  pkgconfig(libgtop-2.0)
BuildRequires:  pkgconfig(libhandy-1)
BuildRequires:  pkgconfig(libnm) >= 1.24
BuildRequires:  pkgconfig(libnma)
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(libpulse-mainloop-glib)
BuildRequires:  pkgconfig(libsecret-1)
BuildRequires:  pkgconfig(libsoup-2.4)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(malcontent-0)
BuildRequires:  pkgconfig(mm-glib)
BuildRequires:  pkgconfig(polkit-gobject-1)
BuildRequires:  pkgconfig(pwquality)
BuildRequires:  pkgconfig(smbclient)
BuildRequires:  pkgconfig(tecla)
BuildRequires:  pkgconfig(udisks2)
BuildRequires:  pkgconfig(upower-glib) >= 0.99.13
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xi)

Requires: glib2%{?_isa} >= %{glib2_version}
Requires: gnome-desktop3%{?_isa} >= %{gnome_stack}
Requires: gnome-settings-daemon%{?_isa} >= %{gnome_stack}
Requires: gsettings-desktop-schemas%{?_isa} >= %{gnome_stack}
Requires: gtk3%{?_isa} >= %{gtk3_version}
Requires: upower%{?_isa} >= %{upower_version}

# Need common
Requires: %{name}-common = %{version}-%{release}

# For user accounts
Requires: accountsservice
Requires: alsa-lib
Requires: glycin-loaders

# For the thunderbolt panel
Recommends: bolt

# For the color panel
Requires: colord

# For the printers panel
Requires: cups-pk-helper
Requires: dbus

# For the info/details panel
Requires: glx-utils
Recommends: switcheroo-control

# For the user languages
Requires: iso-codes

# For the network panel
Recommends: NetworkManager-wifi
Recommends: nm-connection-editor

# For the keyboard support
Requires: tecla

# For parental controls support
Requires: malcontent
Requires: malcontent-control

# Fingerprint support
Requires: fprintd

# For Show Details in the color panel
Recommends: gnome-color-manager

# For the power panel
Recommends: ppd-service
%if 0%{?fedora} && 0%{?fedora} < 41
Suggests: power-profiles-daemon
%else
Suggests: tuned-ppd
%endif

%description
A fork of GNOME Control Center for the Budgie 10 Series.

%package common
# Automatically converted from old format: GPLv2+ and CC-BY-SA - review is highly recommended.
License:        GPL-2.0-or-later AND LicenseRef-Callaway-CC-BY-SA
Summary: Common assets for %{name}
BuildArch: noarch

Requires: hicolor-icon-theme

%description common
This package contains architecture-agnostic common assets for ${name}

%prep
%autosetup -p1 -n %{name}-%{version_no_tilde}

%build
%meson \
    -Ddark_mode_distributor_logo=%{_datadir}/pixmaps/system-logo-white.png \
    -Ddocumentation=true \
    -Dmalcontent=true
%meson_build

%install
%meson_install

# desktop-file-utils 0.29 rejects empty entries in Keywords and several
# translations contain stray ";;" (e.g. Keywords[pa], Keywords[vi])
sed -i 's/;;*/;/g' %{buildroot}%{_datadir}/applications/*.desktop

install -p -m 644 %{SOURCE1} %{buildroot}%{_datadir}/%{name}/introduction/introduction.list
mkdir -p %{buildroot}%{_datadir}/budgie/wm-properties
rm -rf %{buildroot}%{_datadir}/budgie/autostart
rm -rf %{buildroot}%{_datadir}/budgie/cursor-fonts
chrpath --delete %{buildroot}%{_bindir}/%{name}
%find_lang %{name} --all-name --with-gnome

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/*.desktop
appstream-util validate-relax --nonet %{buildroot}%{_datadir}/metainfo/%{rdnn_name}.metainfo.xml

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_libexecdir}/budgie-cc-remote-login-helper
%{_libexecdir}/%{name}-print-renderer
%{_datadir}/applications/*.desktop
%{_datadir}/icons/hicolor/scalable/apps/org.buddiesofbudgie.Settings-*.svg
%{_datadir}/man/man1/%{name}.1*
%{_datadir}/metainfo/%{rdnn_name}.metainfo.xml

%files common -f %{name}.lang
%dir %{_datadir}/budgie
%dir %{_datadir}/%{name}
%dir %{_datadir}/%{name}/keybindings
%dir %{_datadir}/%{name}/pixmaps
%dir %{_datadir}/dbus-1
%dir %{_datadir}/dbus-1/services
%dir %{_datadir}/glib-2.0
%dir %{_datadir}/glib-2.0/schemas
%dir %{_datadir}/pixmaps
%dir %{_datadir}/pixmaps/budgie-faces
%dir %{_datadir}/pixmaps/budgie-faces/legacy
%dir %{_datadir}/sounds/budgie
%dir %{_datadir}/sounds/budgie/default
%dir %{_datadir}/sounds/budgie/default/alerts
%{_datadir}/bash-completion/completions/%{name}
%{_datadir}/dbus-1/services/org.buddiesofbudgie.ControlCenter.service
%{_datadir}/glib-2.0/schemas/org.buddiesofbudgie.ControlCenter.gschema.xml
%{_datadir}/budgie/wm-properties
%{_datadir}/pixmaps/budgie-faces/*.jpg
%{_datadir}/pixmaps/budgie-faces/*.png
%{_datadir}/pixmaps/budgie-faces/legacy/*.jpg
%{_datadir}/pixmaps/budgie-faces/legacy/*.png
%{_datadir}/pixmaps/budgie-logo.png
%{_datadir}/%{name}/introduction/introduction.template
%{_datadir}/%{name}/introduction/introduction.list
%{_datadir}/%{name}/keybindings/*.xml
%{_datadir}/%{name}/keyfile/labwc_keyfile.ini
%{_datadir}/%{name}/pixmaps/noise-texture-light.png
%{_datadir}/icons/hicolor/scalable/*/budgie-*.svg
%{_datadir}/icons/hicolor/scalable/apps/org.buddiesofbudgie.Settings.Devel.svg
%{_datadir}/icons/hicolor/scalable/apps/org.buddiesofbudgie.Settings.svg
%{_datadir}/icons/hicolor/symbolic/apps/org.buddiesofbudgie.Settings-symbolic.svg
%{_datadir}/polkit-1/actions/org.buddiesofbudgie.controlcenter.*.policy
%{_datadir}/polkit-1/rules.d/%{name}.rules
%{_datadir}/sounds/budgie/default/alerts/*.ogg

%changelog
* Thu Dec 03 2026 Jan Grulich <jgrulich@redhat.com> - 2.1.3-4
- Rebuild (CUPS 2.4.20)

* Mon Sep 28 2026 Joshua Strobl <joshua@buddiesofbudgie.org> - 2.1.3-3
- Add patch to fix some runtime criticals and warnings, as well as handling images when no loader is installed

* Thu Sep 10 2026 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 2.1.3-2
- Rebuilt for libxml-2.5.4

* Mon Aug 24 2026 Joshua Strobl <joshua@buddiesofbudgie.org> - 2.1.3-1
- Update to 2.1.3 release
- Fixes BZ#2503792
- Fixes BZ#2499112
- Fixes BZ#2510736

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Thu May 14 2026 Adam Williamson <awilliam@redhat.com> - 2.1.1-2
- Rebuild for new accountsservice soname

* Sat Mar 28 2026 Joshua Strobl <joshua@buddiesofbudgie.org> - 2.1.1-1
- Update to 2.1.1 release
- Fixes BZ#2445518

* Sat Jan 31 2026 Joshua Strobl <joshua@buddiesofbudgie.org> - 2.1.0-1
- Update to 2.1.0 release

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Sun Jan 11 2026 Joshua Strobl <joshua@buddiesofbudgie.org> - 2.0.0-1
- Update to 2.0.0 release

* Sun Nov 23 2025 Joshua Strobl <joshua@buddiesofbudgie.org> - 2.0.0~preview.1-1
- Update to 2.0.0~preview.1

* Sun Sep 07 2025 Joshua Strobl <joshua@buddiesofbudgie.org> - 1.4.1-2
- Reduce gsd dep down to 49.alpha

* Sun Sep 07 2025 Joshua Strobl <joshua@buddiesofbudgie.org> - 1.4.1-1
- Update to 1.4.1 for Budgie Desktop 10.9.3 compatibility for media-keys changes

* Fri Aug 08 2025 Jerry James <loganjerry@gmail.com> - 1.4.0-8
- Stop building for 32-bit x86
- Add additional licenses found on review of the code

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.4.0-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.4.0-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Oct 11 2024 Joshua Strobl <me@joshuastrobl.com> - 1.4.0-5
- Add ppd-service as recommends, tuned-ppd as suggests

* Wed Aug 28 2024 Miroslav Suchý <msuchy@redhat.com> - 1.4.0-4
- convert license to SPDX

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.4.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Mon Jul 15 2024 Kate Hsuan <hpa@redhat.com> - 1.4.0-2
- tuned is the default power profile management daemon in Fedora
- https://pagure.io/fesco/issue/3222

* Sun Mar 17 2024 Joshua Strobl <me@joshuastrobl.com> - 1.4.0-1
- Update to 1.4.0

* Wed Mar 06 2024 Gwyn Ciesla <gwync@protonmail.com> - 1.3.0-4
- goa-backend rebuild

* Tue Jan 23 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.3.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.3.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Aug 4 2023 Joshua Strobl <me@joshuastrobl.com> - 1.3.0-1
- Update to 1.3.0

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.2.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Sun Jan 29 2023 Joshua Strobl <me@joshuastrobl.com> - 1.2.0-1
- Update to 1.2.0

* Wed Jan 18 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.1-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Tue Sep 13 2022 Joshua Strobl <me@joshuastrobl.com> - 1.1.1-6
- Updated to 1.1.1 release

* Sat Aug 06 2022 Joshua Strobl <me@joshuastrobl.com> - 1.1.0-5
- Updated to 1.1.0 release
- Fixes #2113132

* Wed Jul 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.2-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Thu Jul 14 2022 Joshua Strobl <me@joshuastrobl.com> - 1.0.2-3
- Added missing sources file

* Wed Jul 13 2022 Joshua Strobl <me@joshuastrobl.com> - 1.0.2-2
- Updated sources for koji build
- Build fixes for s390 and s390x architectures

* Tue Jul 12 2022 Joshua Strobl <me@joshuastrobl.com> - 1.0.2-1
- Initial packaging of Budgie Control Center
