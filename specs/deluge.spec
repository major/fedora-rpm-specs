Name:           deluge
Version:        2.2.0
Release:        15%{?dist}
Summary:        A GTK+ BitTorrent client with support for DHT, UPnP, and PEX
License:        LicenseRef-Callaway-GPLv3-with-exceptions
URL:            http://deluge-torrent.org/
Source0:        https://ftp.osuosl.org/pub/deluge/source/2.2/%{name}-%{version}.tar.xz
Source1:        https://ftp.osuosl.org/pub/deluge/source/2.2/%{name}-%{version}.tar.xz.sha256
Source2:        deluge-daemon.service
Source3:        deluge-web.service

BuildArch:     noarch
BuildRequires: desktop-file-utils
BuildRequires: intltool
BuildRequires: libappstream-glib
BuildRequires: python3-devel
BuildRequires: python3-wheel
BuildRequires: rb_libtorrent-python3
BuildRequires: systemd-rpm-macros

## add Requires to make into Meta package
Requires: %{name}-common = %{version}-%{release}
Requires: %{name}-gtk = %{version}-%{release}
Requires: %{name}-images = %{version}-%{release}
Requires: %{name}-console = %{version}-%{release}
Requires: %{name}-web = %{version}-%{release}
Requires: %{name}-daemon = %{version}-%{release}

# https://github.com/deluge-torrent/deluge/pull/4024
Patch0:   %{name}-pr4024.patch

%description
Deluge is a new BitTorrent client, created using Python and GTK+. It is
intended to bring a native, full-featured client to Linux GTK+ desktop
environments such as GNOME and XFCE. It supports features such as DHT
(Distributed Hash Tables), PEX (Peer Exchange), and UPnP
(Universal Plug-n-Play) that allow one to more easily share BitTorrent data
even from behind a router with virtually zero configuration of port-forwarding.

%package common
Summary:    Files common to Deluge sub packages
# Automatically converted from old format: GPLv3 with exceptions - review is highly recommended.
License:    LicenseRef-Callaway-GPLv3-with-exceptions
Requires:   rb_libtorrent-python3
%if 0%{?fedora} >= 45
Requires:   python3-pkg-resources
%endif
Recommends: python3-GeoIP

%description common
Common files needed by the Deluge BitTorrent client sub-packages

%package gtk
Summary:    The gtk UI to Deluge
# Automatically converted from old format: GPLv3 with exceptions - review is highly recommended.
License:    LicenseRef-Callaway-GPLv3-with-exceptions
Requires:   %{name}-common = %{version}-%{release}
Requires:   %{name}-images = %{version}-%{release}
Requires:   %{name}-daemon = %{version}-%{release}
## Required for the proper ownership of icon dirs.
Requires:   hicolor-icon-theme
Requires:   gtk3 >= 3.10
Requires:   libayatana-appindicator-gtk3
Requires:   librsvg2
Requires:   python3-cairo
Requires:   python3-gobject
Recommends: python3-dbus
Recommends: python3-pygame

%description gtk
Deluge BitTorrent client GTK graphical user interface

%package images
Summary:    Image files for deluge
# Automatically converted from old format: GPLv3 with exceptions - review is highly recommended.
License:    LicenseRef-Callaway-GPLv3-with-exceptions
%description images
Data files for the GTK and web UIs of the Deluge BitTorrent client

%package console
Summary:    CLI to Deluge
# Automatically converted from old format: GPLv3 with exceptions - review is highly recommended.
License:    LicenseRef-Callaway-GPLv3-with-exceptions
Requires:   %{name}-common = %{version}-%{release}
Requires:   %{name}-daemon = %{version}-%{release}
%description console
Deluge BitTorrent client command line interface

%package web
Summary:    Web interface to Deluge
# Automatically converted from old format: GPLv3 with exceptions - review is highly recommended.
License:    LicenseRef-Callaway-GPLv3-with-exceptions
Requires:   python3-mako
Requires:   %{name}-common = %{version}-%{release}
Requires:   %{name}-images = %{version}-%{release}
Requires:   %{name}-daemon = %{version}-%{release}

%description web
Deluge BitTorrent client web interface

%package daemon
Summary:    The Deluge daemon
# Automatically converted from old format: GPLv3 with exceptions - review is highly recommended.
License:    LicenseRef-Callaway-GPLv3-with-exceptions
Requires:   %{name}-common = %{version}-%{release}

%description daemon
Files for the Deluge daemon

%prep
%autosetup -p1

# Create a sysusers.d config file
cat >deluge.sysusers.conf <<EOF
u deluge - 'deluge daemon account' %{_sharedstatedir}/%{name} -
EOF

# Remove shebangs from python files that are not wrapper scripts
find deluge -name "*.py" -exec sed -i -e '/^#!\s*\/usr\/bin\/env python/d' -e '/^#!\s*\/usr\/bin\/python/d' -e '/^#!\s*\/usr\/bin\/env python3/d' -e '/^#!\s*\/usr\/bin\/python3/d' {} +

%generate_buildrequires
%pyproject_buildrequires

%build
# Generate desktop and metainfo files so they are available when setup.py is run by pyproject_wheel
intltool-merge --desktop-style --utf8 --quiet deluge/i18n deluge/ui/data/share/applications/deluge.desktop.in deluge/ui/data/share/applications/deluge.desktop
intltool-merge --xml-style --utf8 --quiet deluge/i18n deluge/ui/data/share/metainfo/deluge.metainfo.xml.in deluge/ui/data/share/metainfo/deluge.metainfo.xml

%pyproject_wheel

%install
%pyproject_install

# http://dev.deluge-torrent.org/ticket/2034
mkdir -p %{buildroot}%{_unitdir}
install -m644 %{SOURCE2} %{buildroot}%{_unitdir}/%{name}-daemon.service
install -m644 %{SOURCE3} %{buildroot}%{_unitdir}/%{name}-web.service
mkdir -p %{buildroot}%{_sharedstatedir}/%{name}

desktop-file-install  \
    --dir %{buildroot}%{_datadir}/applications    \
    --copy-name-to-generic-name            \
    --add-mime-type=application/x-bittorrent    \
    --delete-original                \
    --remove-category=Application            \
    %{buildroot}%{_datadir}/applications/%{name}.desktop

appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{name}.metainfo.xml

## NOTE: The lang files should REEEAALLLY be in a standard place such as
##       /usr/share/locale or similar. It'd make things so much nicer for
##       the packaging. :O
## A bit of sed magic to mark the translation files with %%lang, taken from
## find-lang.sh (part of the rpm-build package) and tweaked somewhat. We
## cannot (unfortunately) call find-lang directly since it's not on a
## "$PREFIX/share/locale/"-ish directory tree.

pushd %{buildroot}
    find -type f -o -type l \
        | sed '
            s:%{buildroot}%{python3_sitelib}::
            s:^\.::
            s:\(.*/deluge/i18n/\)\([^/_]\+\)\(.*\.mo$\):%lang(\2) \1\2\3:
            s:^\([^%].*\)::
            s:%lang(C) ::
            /^$/d' \
    > %{name}.lang

## Now we move that list back to our sources, so that '%%files -f' can find it
## properly.
popd && mv %{buildroot}/%{name}.lang .

install -m0644 -D deluge.sysusers.conf %{buildroot}%{_sysusersdir}/deluge.conf

%check
%py3_check_import deluge

%files

%files common -f %{name}.lang
%doc CHANGELOG.md LICENSE README.md

%{python3_sitelib}/%{name}-*.dist-info/
%dir %{python3_sitelib}/%{name}
%{python3_sitelib}/%{name}/__pycache__
%{python3_sitelib}/%{name}/*.py*
%{python3_sitelib}/%{name}/plugins
%{python3_sitelib}/%{name}/core
%dir %{python3_sitelib}/%{name}/ui
%{python3_sitelib}/%{name}/ui/__pycache__
%{python3_sitelib}/%{name}/ui/*.py*
# includes %%name.pot too
%dir %{python3_sitelib}/%{name}/i18n
%dir %{python3_sitelib}/%{name}/i18n/*
%dir %{python3_sitelib}/%{name}/i18n/*/LC_MESSAGES
%{python3_sitelib}/%{name}/i18n/__pycache__/*
%{python3_sitelib}/%{name}/i18n/*.py

%files images
# only pixmaps dir is in data so I own it all
%{python3_sitelib}/%{name}/ui/data
# if someone decides to only install images
%dir %{python3_sitelib}/%{name}

%files gtk
%{_bindir}/%{name}
%{_bindir}/%{name}-gtk
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}*
%{_datadir}/pixmaps/%{name}.*
%{_metainfodir}/%{name}.metainfo.xml
%{python3_sitelib}/%{name}/ui/gtk3
%{_mandir}/man?/%{name}-gtk*
%{_mandir}/man?/%{name}.1*

%files console
%{_bindir}/%{name}-console
%{python3_sitelib}/%{name}/ui/console
%{_mandir}/man?/%{name}-console*

%files web
%{_bindir}/%{name}-web
%{python3_sitelib}/%{name}/ui/web
%{_mandir}/man?/%{name}-web*
%{_unitdir}/%{name}-web.service

%files daemon
%{_bindir}/%{name}d
%{_unitdir}/%{name}-daemon.service
%attr(-,%{name}, %{name})%{_sharedstatedir}/%{name}/
%{_mandir}/man?/%{name}d*
%{_sysusersdir}/deluge.conf



%post daemon
%systemd_post deluge-daemon.service

%post web
%systemd_post deluge-web.service

%preun daemon
%systemd_preun deluge-daemon.service

%preun web
%systemd_preun deluge-web.service

%postun daemon
%systemd_postun_with_restart deluge-daemon.service

%postun web
%systemd_postun_with_restart deluge-web.service

%changelog
* Tue Dec 15 2026 Michael Cronenworth <mike@cchtml.com> - 2.2.0-15
- Apply patch for CVE-2026-144676 (RHBZ#2598491)

* Thu Nov 12 2026 Eduardo Echeverria <echevemaster@gmail.com> - 2.2.0-14
- Require libayatana-appindicator instead of the unmaintained libappindicator

* Sun Sep 20 2026 Leigh Scott <leigh123linux@gmail.com> - 2.2.0-13
- Add requires python3-pkg-resources for f45+

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.2.0-12
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Mon Jun 15 2026 Filipe Rosset <filiperosset@fedoraproject.org> - 2.2.0-11
- rollback wrong Requires

* Sun Jun 14 2026 Filipe Rosset <filiperosset@fedoraproject.org> - 2.2.0-10
- spec modernization, fixes rhbz#2377240

* Thu Jun 04 2026 Python Maint <python-maint@redhat.com> - 2.2.0-9
- Rebuilt for Python 3.15

* Tue May 12 2026 Miro Hrončok <mhroncok@redhat.com> - 2.2.0-8
- Add runtime dependency on python3-pkg-resources

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.2.0-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.2.0-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 2.2.0-5
- Rebuilt for Python 3.14.0rc3 bytecode

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 2.2.0-4
- Rebuilt for Python 3.14.0rc2 bytecode

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.2.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Jun 03 2025 Python Maint <python-maint@redhat.com> - 2.2.0-2
- Rebuilt for Python 3.14

* Thu May 01 2025 Michael Cronenworth <mike@cchtml.com> - 2.2.0-1
- Version update

* Tue Feb 11 2025 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 2.1.1-12
- Add sysusers.d config file to allow rpm to create users/groups automatically

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.1-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Wed Aug 28 2024 Mamoru TASAKA <mtasaka@fedoraproject.org> - 2.1.1-10
- Backport upstream patch to support python 3.13 cgi module removal (bug 2292651)

* Wed Aug 28 2024 Miroslav Suchý <msuchy@redhat.com> - 2.1.1-9
- convert license to SPDX

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.1-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Sat Jun 08 2024 Python Maint <python-maint@redhat.com> - 2.1.1-7
- Rebuilt for Python 3.13

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.1-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.1-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Thu Jun 15 2023 Python Maint <python-maint@redhat.com> - 2.1.1-3
- Rebuilt for Python 3.12

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Aug 25 2022 Michael Cronenworth <mike@cchtml.com> - 2.1.1-1
- Version update (RHBZ#2120243)

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.5-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Sun Jun 19 2022 Python Maint <python-maint@redhat.com> - 2.0.5-3
- Rebuilt for Python 3.11

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.5-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Wed Dec 15 2021 Michael Cronenworth <mike@cchtml.com> - 2.0.5-1
- Version update

* Mon Dec 13 2021 Michael Cronenworth <mike@cchtml.com> - 2.0.4-1
- Version update

* Mon Dec 06 2021 Michael Cronenworth <mike@cchtml.com> - 2.0.3-20
- Add patch for compatbility with rb_libtorrent 2.0 (RHBZ#2007467)

* Mon Dec 06 2021 Michael Cronenworth <mike@cchtml.com> - 2.0.3-19
- Add patches for compatbility with rb_libtorrent 2.0 (RHBZ#2026730)

* Tue Aug 31 2021 Michael Cronenworth <mike@cchtml.com> - 2.0.3-18
- Add patch for pidfile option (RHBZ#1969597)

* Wed Jul 21 2021 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.3-17
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri Jun 04 2021 Python Maint <python-maint@redhat.com> - 2.0.3-16
- Rebuilt for Python 3.10

* Tue May 25 2021 Leigh Scott <leigh123linux@gmail.com> - 2.0.3-15
- Rebuild for new libtorrent

* Tue Mar 02 2021 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 2.0.3-14
- Rebuilt for updated systemd-rpm-macros
  See https://pagure.io/fesco/issue/2583.

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.3-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Tue Aug 18 2020 Michael Cronenworth <mike@cchtml.com> - 2.0.3-12
- Restructure Requires
- Add patch for GTK comparing None types (RHBZ#1812790)

* Tue Aug 18 2020 Michael Cronenworth <mike@cchtml.com> - 2.0.3-11
- Update patch for Python 3.8 compatibility (RHBZ#1868902)

* Sun Aug 09 2020 Michael Cronenworth <mike@cchtml.com> - 2.0.3-10
- Add patch for minor Python 3.8+ compatibility (RHBZ#1867427)

* Mon Jul 27 2020 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.3-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Tue May 26 2020 Miro Hrončok <mhroncok@redhat.com> - 2.0.3-8
- Rebuilt for Python 3.9

* Tue Apr 21 2020 Michael Cronenworth <mike@cchtml.com> - 2.0.3-7
- Fix torrent status GTK UI placement (RHBZ#1826485)

* Tue Jan 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.3-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Mon Oct 28 2019 Michael Cronenworth <mike@cchtml.com> - 2.0.3-5
- Fix web service due to command argument change (RHBZ#1756658)

* Tue Sep 10 2019 Michael Cronenworth <mike@cchtml.com> - 2.0.3-4
- Add requires on service identity (RHBZ#1655013)

* Mon Aug 19 2019 Miro Hrončok <mhroncok@redhat.com> - 2.0.3-3
- Rebuilt for Python 3.8

* Wed Jul 24 2019 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Tue Jul 02 2019 Michael Cronenworth <mike@cchtml.com> - 2.0.3-1
- Version update

