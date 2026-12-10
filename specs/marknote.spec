Name:          marknote
Version:       1.7.0
Release:       2%{?dist}
License:       BSD-3-Clause AND CC-BY-SA-4.0 AND CC0-1.0 AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-only AND GPL-3.0-or-later AND LGPL-2.0-only AND LGPL-2.1-or-later AND LGPL-3.0-only
Summary:       A simple markdown note management app for KDE
URL:           https://apps.kde.org/%{name}/

Source0:       https://download.kde.org/stable/%{name}/%{name}-%{version}.tar.xz

BuildRequires: extra-cmake-modules
BuildRequires: gcc-c++
BuildRequires: kf6-rpm-macros
BuildRequires: desktop-file-utils
BuildRequires: libappstream-glib

BuildRequires: cmake(Qt6Core)
BuildRequires: cmake(Qt6Gui)
BuildRequires: cmake(Qt6Qml)
BuildRequires: cmake(Qt6QuickControls2)
BuildRequires: cmake(Qt6Svg)
BuildRequires: cmake(Qt6Widgets)

BuildRequires: cmake(KF6Kirigami)
BuildRequires: cmake(KF6KirigamiAddons)
BuildRequires: cmake(KF6I18n)
BuildRequires: cmake(KF6Config)
BuildRequires: cmake(KF6CoreAddons)
BuildRequires: cmake(KF6ColorScheme)
BuildRequires: cmake(KF6XmlGui)
BuildRequires: cmake(KF6Crash)
BuildRequires: cmake(KF6BreezeIcons)
BuildRequires: cmake(KF6IconThemes)
BuildRequires: cmake(KF6Notifications)
BuildRequires: cmake(KF6WindowSystem)
BuildRequires: cmake(KF6ItemModels)
BuildRequires: cmake(KF6Mime)

BuildRequires: cmake(md4qt)

Requires:      hicolor-icon-theme
Requires:      qt6qml(org.kde.iconthemes)
Requires:      qt6qml(org.kde.kirigamiaddons.components)
Requires:      qt6qml(org.kde.kitemmodels)
Requires:      qt6qml(org.kde.sonnet)
Requires:      qt6qml(org.kde.desktop)
Requires:      qt6qml(org.kde.kirigami)
Requires:      qt6qml(org.kde.syntaxhighlighting)

%description
Marknote lets you create rich text notes and easily organize them
into notebooks. You can personalize your notebooks by choosing an
icon and accent color for each one, making it easy to distinguish
between them and keep your notes at your fingertips.


%prep
%autosetup -p1


%build
%cmake_kf6
%cmake_build


%install
%cmake_install
%find_lang %{name} --with-man --with-qt --all-name

%check
desktop-file-validate %{buildroot}%{_kf6_datadir}/applications/org.kde.marknote.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/*.metainfo.xml ||:

%files -f %{name}.lang
%license LICENSES/*
%{_kf6_bindir}/marknote
%{_kf6_datadir}/applications/org.kde.marknote.desktop
%{_kf6_datadir}/icons/hicolor/scalable/apps/org.kde.marknote.svg
%{_kf6_metainfodir}/org.kde.%{name}.metainfo.xml
%{_kf6_datadir}/config.kcfg/marknotesettings.kcfg
%{_kf6_datadir}/knotifications6/marknote.notifyrc
%{_kf6_datadir}/krunner/dbusplugins/plasma-runner-marknote.desktop

%changelog
* Wed Dec 09 2026 Jan Grulich <jgrulich@redhat.com> - 1.7.0-2
- Rebuild (qt6)

* Mon Nov 30 2026 Steve Cossette <farchord@gmail.com> - 1.7.0-1
- 1.7.0

* Sun Nov 15 2026 Yaakov Selkowitz <yselkowi@redhat.com> - 1.6.0-4
- Migrate from KPim6Mime to KF6Mime

* Fri Oct 23 2026 Jan Grulich <jgrulich@redhat.com> - 1.6.0-3
- Rebuild (qt6)

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.6.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri May 29 2026 Steve Cossette <farchord@gmail.com> - 1.6.0-1
- 1.6.0

* Thu May 14 2026 Jan Grulich <jgrulich@redhat.com> - 1.5.2-2
- Rebuild (qt6)

* Mon May 04 2026 Steve Cossette <farchord@gmail.com> - 1.5.2-1
- 1.5.2

* Fri Apr 17 2026 Jan Grulich <jgrulich@redhat.com> - 1.4.1-3
- Rebuild (qt6)

* Mon Feb 02 2026 Steve Cossette <farchord@gmail.com> - 1.4.1-2
- Added missing runtime deps

* Fri Jan 23 2026 Steve Cossette <farchord@gmail.com> - 1.4.1-1
- 1.4.1

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.3.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.3.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Fri Jan 17 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.3.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Mon Aug 26 2024 Yaakov Selkowitz <yselkowi@redhat.com> - 1.3.0-1
- 1.3.0

* Thu Jul 18 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Mon Apr 01 2024 Steve Cossette <farchord@gmail.com> - 1.1.1-1
- 1.1.1

* Sat Mar 30 2024 Steve Cossette <farchord@gmail.com> - 1.0.0-1
- Initial Release
