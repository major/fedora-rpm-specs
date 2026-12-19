Name:           plank-player
Version:        26.11.0
Release:        1%{?dist}
Summary:        Multimedia player for Plasma Bigscreen

License:        BSD-2-Clause AND CC0-1.0 AND GPL-2.0-or-later
URL:            https://invent.kde.org/plasma-bigscreen/plank-player
Source0:        https://download.kde.org/unstable/plank-player/%{version}/%{name}-%{version}.tar.xz

BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  extra-cmake-modules

BuildRequires:  libappstream-glib
BuildRequires:  desktop-file-utils

BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6Multimedia)
BuildRequires:  cmake(Qt6Concurrent)

BuildRequires:  cmake(KF6Config)
BuildRequires:  cmake(KF6I18n)
BuildRequires:  cmake(KF6Kirigami)
BuildRequires:  cmake(KF6KIO)

Requires:       qt6qml(org.kde.bigscreen.ui)
BuildRequires:  qt6qml(org.kde.bigscreen.ui)
Requires:       hicolor-icon-theme

%description
Multimedia Player for playing local files on
Plasma Bigscreen allowing navigation with just
a remote control.

%prep
%autosetup -p1

%conf
%cmake_kf6

%build
%cmake_build

%install
%cmake_install
%find_lang %{name}

%check
desktop-file-validate %{buildroot}%{_kf6_datadir}/applications/org.kde.%{name}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_kf6_metainfodir}/org.kde.%{name}.metainfo.xml

%files -f %{name}.lang
%license LICENSES/*
%doc README.md
%{_kf6_bindir}/plank-player
%{_kf6_datadir}/applications/org.kde.plank-player.desktop
%{_kf6_metainfodir}/org.kde.plank-player.metainfo.xml
%{_kf6_datadir}/icons/hicolor/scalable/apps/org.kde.plank-player.svg

%changelog
* Sat Nov 07 2026 Steve Cossette <farchord@gmail.com> - 26.11.0-1
- Initial Release
