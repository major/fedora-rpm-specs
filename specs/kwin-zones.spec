Name:          kwin-zones
Version:       1.0.13
Release:       6%{?dist}
Summary:       Wayland ext-zones for KWin

License:       BSD-3-Clause AND GPL-2.0-or-later AND CC0-1.0 AND MIT
URL:           https://invent.kde.org/automotive/%{name}

Source:        https://download.kde.org/stable/%{name}/%{name}-%{version}.tar.xz

BuildRequires: kf6-rpm-macros
BuildRequires: extra-cmake-modules
BuildRequires: gcc-c++
BuildRequires: cmake

BuildRequires: cmake(Qt6Core)
BuildRequires: cmake(Qt6Gui)
BuildRequires: cmake(Qt6Widgets)
BuildRequires: cmake(qt6waylandscannertools)
BuildRequires: pkgconfig(epoxy)
BuildRequires: pkgconfig(libdrm)
BuildRequires: cmake(Qt6GuiPrivate)

BuildRequires: cmake(KF6Config)
BuildRequires: cmake(KWin)
BuildRequires: pkgconfig(wayland-protocols)
BuildRequires: pkgconfig(wayland-client)

# kwin-zones must be used with the kwin version it was built against
%{?_kwin:Requires: %{_kwin}%{?_isa} = %{_kwin_version}}

%description
%{summary}.

%prep
%autosetup -p1

%build
%cmake_kf6
%cmake_build

%install
%cmake_install

%files
%license LICENSES/*
%doc README.md
%{_kf6_qtplugindir}/kwin/plugins/KWinZones.so
%{_kf6_qmldir}/org/kde/zones/

%changelog
* Wed Dec 09 2026 Jan Grulich <jgrulich@redhat.com> - 1.0.13-6
- Rebuild (qt6)

* Wed Dec 02 2026 Steve Cossette <farchord@gmail.com> - 1.0.13-5
- Rebuild for kwin update

* Fri Nov 13 2026 Steve Cossette <farchord@gmail.com> - 1.0.13-4
- Bump for kwin update

* Sat Oct 31 2026 Neal Gompa <ngompa@fedoraproject.org> - 1.0.13-3
- Explicitly depend on the version of kwin it was built against

* Sat Oct 24 2026 Jan Grulich <jgrulich@redhat.com> - 1.0.13-2
- Rebuild (qt6)

* Sat Oct 24 2026 Steve Cossette <steve@ninjasinpajamas.ca> - 1.0.13-1
- 1.0.13

* Fri Oct 23 2026 Jan Grulich <jgrulich@redhat.com> - 1.0.12-7
- Rebuild (qt6)

* Fri Aug 28 2026 Steve Cossette <farchord@gmail.com> - 1.0.12-6
- Bump for new kwin

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.12-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Thu May 14 2026 Jan Grulich <jgrulich@redhat.com> - 1.0.12-4
- Rebuild (qt6)

* Sun May 03 2026 Steve Cossette <farchord@gmail.com> - 1.0.12-3
- Rebuild

* Thu Apr 16 2026 Jan Grulich <jgrulich@redhat.com> - 1.0.12-2
- Rebuild (qt6)

* Wed Apr 15 2026 Steve Cossette <farchord@gmail.com> - 1.0.12-1
- 1.0.12

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.11-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Tue Sep 2 2025 Steve Cossette <farchord@gmail.com> - 1.0.11-1
- 1.0.11
