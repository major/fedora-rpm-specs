Name:           aura-browser
Version:        26.11.0
Release:        1%{?dist}
Summary:        Web browser for Plasma Bigscreen

# GPL-3.0-only and GPL-3.0-or-later isn't actually used
License:        BSD-2-Clause AND CC0-1.0 AND GPL-2.0-or-later AND LGPL-2.0-or-later AND MPL-2.0
URL:            https://invent.kde.org/plasma-bigscreen/aura-browser
Source0:        https://download.kde.org/unstable/%{name}/%{version}/%{name}-%{version}.tar.xz

# handled by qt6-srpm-macros, which defines %%qt6_qtwebengine_arches
%{?qt6_qtwebengine_arches:ExclusiveArch: %{qt6_qtwebengine_arches}}

BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  extra-cmake-modules
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6WebChannelQuick)
BuildRequires:  cmake(Qt6WebEngineQuick)

BuildRequires:  cmake(KF6Config)
BuildRequires:  cmake(KF6CoreAddons)
BuildRequires:  cmake(KF6Crash)
BuildRequires:  cmake(KF6DBusAddons)
BuildRequires:  cmake(KF6I18n)
BuildRequires:  cmake(KF6Kirigami)

BuildRequires:  qt6qml(org.kde.bigscreen.ui)
Requires:       qt6qml(org.kde.bigscreen.ui)
Requires:       qt6qml(org.kde.kirigami)
Requires:       hicolor-icon-theme

%description
Browser for a fully immersed Big Screen
experience allowing you to navigate the world wide web
using just your remote control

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
%{_kf6_bindir}/aura-browser
%{_kf6_datadir}/applications/org.kde.aura-browser.desktop
%{_kf6_datadir}/icons/hicolor/scalable/apps/org.kde.aura-browser.svg
%{_kf6_metainfodir}/org.kde.aura-browser.metainfo.xml


%changelog
* Sat Nov 07 2026 Steve Cossette <farchord@gmail.com> - 26.11.0-1
- Initial release
