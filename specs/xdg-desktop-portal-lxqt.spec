Name:          xdg-desktop-portal-lxqt
Version:       1.5.0
Release:       2%{?dist}
Summary:       A backend implementation for xdg-desktop-portal that is using Qt/KF5/libfm-qt
License:       LGPL-2.0-or-later
URL:           https://lxqt-project.org
Source0:       https://github.com/lxqt/%{name}/releases/download/%{version}/%{name}-%{version}.tar.xz

BuildRequires: cmake
BuildRequires: desktop-file-utils
BuildRequires: gcc-c++
BuildRequires: systemd-rpm-macros

BuildRequires: cmake(lxqt2-build-tools)
BuildRequires: cmake(Qt6Core) >= 6.10.0
BuildRequires: cmake(Qt6DBus)
BuildRequires: cmake(Qt6Widgets)
BuildRequires: cmake(fm-qt6)
BuildRequires: cmake(KF6WindowSystem)

BuildRequires: pkgconfig(libexif)
BuildRequires: pkgconfig(glib-2.0)

Requires:      dbus-common
Requires:      xdg-desktop-portal

%description
%{summary}

%prep
%autosetup -p1

%conf
%cmake

%build
%cmake_build

%install
%cmake_install

%post
%systemd_user_post %{name}.service

%preun
%systemd_user_preun %{name}.service

%postun
%systemd_user_postun_with_restart %{name}.service
%systemd_user_postun_with_reload %{name}.service
%systemd_user_postun %{name}.service

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/org.freedesktop.impl.portal.desktop.lxqt.desktop

%files
%doc CHANGELOG README.md
%license LICENSE
%dir %{_datadir}/xdg-desktop-portal
%dir %{_datadir}/xdg-desktop-portal/portals
%{_datadir}/xdg-desktop-portal/portals/lxqt.portal
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.desktop.lxqt.service
%{_datadir}/applications/org.freedesktop.impl.portal.desktop.lxqt.desktop
%{_datadir}/xdg-desktop-portal/lxqt-portals.conf
%{_libexecdir}/xdg-desktop-portal-lxqt
%{_userunitdir}/%{name}.service

%changelog
* Wed Dec 09 2026 Jan Grulich <jgrulich@redhat.com> - 1.5.0-2
- Rebuild (qt6)

* Thu Nov 12 2026 Shawn W Dunn <sfalken@kalpadesktop.org> - 1.5.0-1
- Update to 1.5.0

* Fri Oct 23 2026 Jan Grulich <jgrulich@redhat.com> - 1.4.0-4
- Rebuild (qt6)

* Fri Jul 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.4.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Thu May 14 2026 Jan Grulich <jgrulich@redhat.com> - 1.4.0-2
- Rebuild (qt6)

* Thu Apr 23 2026 Shawn W Dunn <sfalken@kalpadesktop.org> - 1.4.0-1
- Update to 1.4.0

* Fri Apr 17 2026 Jan Grulich <jgrulich@redhat.com> - 1.3.0-3
- Rebuild (qt6)

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.3.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Thu Nov 06 2025 Shawn W Dunn <sfalken@opensuse.org> - 1.3.0-1
- Update to 1.3.0

* Fri Oct 03 2025 Jan Grulich <jgrulich@redhat.com> - 1.2.0-4
- Rebuild (qt6)

* Wed Oct 01 2025 Adam Williamson <awilliam@redhat.com> - 1.2.0-3
- Drop explicit libfm-qt dependency (it's broken and unneeded)

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.2.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Fri Apr 18 2025 Shawn W. Dunn <sfalken@cloverleaf-linux.org> - 1.2.0-1
- 1.2.0

* Tue Mar 25 2025 Jan Grulich <jgrulich@redhat.com> - 1.1.0-3
- Rebuild (qt6)

* Sun Jan 19 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Sun Nov 10 2024 Steve Cossette <farchord@gmail.com> - 1.1.0-1
- 1.1.0

* Mon Oct 14 2024 Jan Grulich <jgrulich@redhat.com> - 1.0.2-2
- Rebuild (qt6)

* Tue Jul 16 2024 Steve Cossette <farchord@gmail.com> - 1.0.2-1
- 1.0.2

* Thu Apr 18 2024 Steve Cossette <farchord@gmail.com> - 1.0.0-1
- 1.0.0

* Sat Jan 27 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Dec 24 2023 Zamir SUN <sztsian@gmail.com> - 0.5.0-1
- Update version to 0.5.0

* Fri Jul 28 2023 Zamir SUN <sztsian@gmail.com> - 0.4.0-1
- Update version to 0.4.0

* Sat Jul 22 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Sat Jan 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Tue Nov 29 2022 Zamir SUN <sztsian@gmail.com> - 0.3.0-1
- Update version to 0.3.0

* Thu Sep 15 2022 Zamir SUN <sztsian@gmail.com> - 0.2.0-1
- Initial packaging
