Name:           keepsecret
Version:        26.12.0
Release:        1%{?dist}
Summary:        Client for a Secret Service compatible provider

License:        BSD-2-Clause AND BSD-3-Clause AND CC-BY-4.0 AND CC0-1.0 AND FSFAP AND GPL-2.0-or-later AND LGPL-2.0-or-later AND LGPL-2.1-or-later
URL:            https://apps.kde.org/keepsecret/
Source0:        https://download.kde.org/%{stable_kf6}/release-service/%{version}/src/%{name}-%{version}.tar.xz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++

BuildRequires:  kf6-rpm-macros
BuildRequires:  extra-cmake-modules
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6Svg)
BuildRequires:  cmake(Qt6Widgets)

BuildRequires:  cmake(KF6Kirigami)
BuildRequires:  cmake(KF6CoreAddons)
BuildRequires:  cmake(KF6Config)
BuildRequires:  cmake(KF6I18n)
BuildRequires:  cmake(KF6ItemModels)
BuildRequires:  cmake(KF6DBusAddons)
BuildRequires:  cmake(KF6Crash)

BuildRequires:  pkgconfig(libsecret-1)
BuildRequires:  cmake(KF6KirigamiAppComponents)

Requires:       qt6qml(org.kde.kirigamiaddons.components)
Requires:       qt6qml(org.kde.kirigamiaddons.formcard)
Requires:       qt6qml(org.kde.config)
Requires:       qt6qml(org.kde.coreaddons)
Requires:       qt6qml(org.kde.kirigami)
Requires:       qt6qml(org.kde.kirigami.actioncollection)
Requires:       qt6qml(org.kde.kitemmodels)
Requires:       hicolor-icon-theme

%description
KeepSecret is a Password manager GUI intended to be a
client for a Secret Service compatible provider.

%prep
%autosetup -p1


%build
%cmake
%cmake_build


%install
%cmake_install
%find_lang %{name}

%check
appstream-util validate-relax --nonet %{buildroot}%{_kf6_metainfodir}/org.kde.keepsecret.*.xml
desktop-file-validate %{buildroot}%{_kf6_datadir}/applications/org.kde.keepsecret.desktop

%files -f %{name}.lang
%license LICENSES/*
%doc README.md
%{_kf6_bindir}/keepsecret
%{_kf6_datadir}/applications/org.kde.keepsecret.desktop
%{_kf6_metainfodir}/org.kde.keepsecret.metainfo.xml
%{_kf6_datadir}/qlogging-categories6/keepsecret.categories
%{_kf6_datadir}/icons/hicolor/scalable/apps/org.kde.keepsecret.svg

%changelog
* Wed Dec 09 2026 Steve Cossette <farchord@gmail.com> - 26.12.0-1
- 26.12.0

* Fri Nov 27 2026 Steve Cossette <farchord@gmail.com> - 26.11.90-1
- 26.11.90

* Mon Nov 23 2026 Yaakov Selkowitz <yselkowi@redhat.com> - 26.08.3-2
- Add missing kirigami-app-components dependency

* Sun Nov 15 2026 Steve Cossette <farchord@gmail.com> - 26.11.80-1
- 26.11.80

* Sun Nov 08 2026 Steve Cossette <farchord@gmail.com> - 26.08.3-1
- 26.08.3

* Fri Oct 23 2026 Jan Grulich <jgrulich@redhat.com> - 26.08.2-2
- Rebuild (qt6)

* Thu Oct 08 2026 Steve Cossette <farchord@gmail.com> - 26.08.2-1
- 26.08.2

* Wed Sep 09 2026 Steve Cossette <farchord@gmail.com> - 26.08.1-1
- 26.08.1

* Fri Aug 14 2026 Steve Cossette <farchord@gmail.com> - 26.08.0-1
- 26.08.0

* Fri Jul 31 2026 Steve Cossette <farchord@gmail.com> - 26.07.90-1
- 26.07.90

* Wed Jul 29 2026 Steve Cossette <farchord@gmail.com> - 26.07.80-1
- 26.07.80

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri May 01 2026 Steve Cossette <farchord@gmail.com> - 1.1.0-1
- 1.1.0

* Fri Apr 17 2026 Jan Grulich <jgrulich@redhat.com> - 1.0.0-3
- Rebuild (qt6)

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Dec 12 2025 Steve Cossette <farchord@gmail.com> - 1.0.0-1
- Initial Release
