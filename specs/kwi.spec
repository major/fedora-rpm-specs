%global qt_minver 6.11
%global kf_minver 6.29
%global ghvt_minver 1.1.0
%global rdnn_name org.kde.%{name}

Name:           kwi
Version:        0.3.0
Release:        3%{?dist}
Summary:        Modern and fast terminal for KDE Plasma and other desktops

SourceLicense:  (LGPL-2.1-only OR LGPL-3.0-only) AND (GPL-2.0-only OR GPL-3.0-only) AND BSD-2-Clause AND CC-BY-SA-4.0 AND CC0-1.0 AND MIT
License:        (GPL-2.0-only OR GPL-3.0-only) AND BSD-2-Clause AND CC-BY-SA-4.0 AND CC0-1.0
URL:            https://apps.kde.org/kwi/
Source:         https://download.kde.org/stable/%{name}/%{version}/%{name}-%{version}.tar.xz

# ghostty-vt is written in Zig, so constrain to zig arches
ExclusiveArch:  %{zig_arches}

BuildRequires:  cmake
BuildRequires:  extra-cmake-modules
BuildRequires:  gcc-c++
BuildRequires:  kf6-rpm-macros
BuildRequires:  zig-rpm-macros

BuildRequires:  cmake(ghostty-vt) >= %{ghvt_minver}

BuildRequires:  cmake(Qt6Core) >= %{qt_minver}
BuildRequires:  cmake(Qt6Gui) >= %{qt_minver}
BuildRequires:  cmake(Qt6GuiPrivate) >= %{qt_minver}
BuildRequires:  cmake(Qt6Quick) >= %{qt_minver}
BuildRequires:  cmake(Qt6Qml) >= %{qt_minver}
BuildRequires:  cmake(Qt6QmlIntegration) >= %{qt_minver}
BuildRequires:  cmake(Qt6QuickControls2) >= %{qt_minver}
BuildRequires:  cmake(Qt6Concurrent) >= %{qt_minver}
BuildRequires:  cmake(Qt6DBus) >= %{qt_minver}
BuildRequires:  cmake(Qt6Network) >= %{qt_minver}
BuildRequires:  cmake(Qt6ShaderTools) >= %{qt_minver}
BuildRequires:  cmake(Qt6Widgets) >= %{qt_minver}
BuildRequires:  cmake(Qt6Svg) >= %{qt_minver}
BuildRequires:  cmake(Qt6QuickWidgets) >= %{qt_minver}
BuildRequires:  cmake(KF6CoreAddons) >= %{kf_minver}
BuildRequires:  cmake(KF6Config) >= %{kf_minver}
BuildRequires:  cmake(KF6GuiAddons) >= %{kf_minver}
BuildRequires:  cmake(KF6I18n) >= %{kf_minver}
BuildRequires:  cmake(KF6Kirigami) >= %{kf_minver}
BuildRequires:  cmake(KF6Pty) >= %{kf_minver}
BuildRequires:  cmake(KF6KIO) >= %{kf_minver}
BuildRequires:  cmake(KF6Notifications) >= %{kf_minver}
BuildRequires:  cmake(KF6WindowSystem) >= %{kf_minver}
BuildRequires:  cmake(KF6ColorScheme) >= %{kf_minver}
BuildRequires:  cmake(KF6DBusAddons) >= %{kf_minver}
BuildRequires:  cmake(KF6Parts) >= %{kf_minver}
BuildRequires:  cmake(KF6XmlGui) >= %{kf_minver}
BuildRequires:  cmake(KF6WidgetsAddons) >= %{kf_minver}
BuildRequires:  cmake(KF6IconThemes) >= %{kf_minver}

BuildRequires:  cmake(KF6KirigamiAddons) >= 1.11
BuildRequires:  cmake(KF6KirigamiAppComponents) >= 1.1

BuildRequires:  qt6qml(org.kde.desktop)
BuildRequires:  qt6qml(org.kde.kitemmodels)
Requires:       qt6qml(org.kde.desktop)
Requires:       qt6qml(org.kde.kitemmodels)

# Scanned the source code for these
Requires:       qt6qml(org.kde.ki18n)
Requires:       qt6qml(org.kde.kirigami.actioncollection)
Requires:       qt6qml(org.kde.kirigamiaddons.settings)
Requires:       qt6qml(org.kde.kirigami)
Requires:       qt6qml(org.kde.kirigami.delegates)
Requires:       qt6qml(org.kde.kirigami.dialogs)
Requires:       qt6qml(org.kde.kirigami.forms)
Requires:       qt6qml(org.kde.notification)
Requires:       qt6qml(org.kde.union.impl)
Requires:       qt6qml(Qt.labs.platform)
Requires:       qt6qml(QtQml.Models)
Requires:       qt6qml(QtQuick)
Requires:       qt6qml(QtQuick.Controls)
Requires:       qt6qml(QtQuick.Dialogs)
Requires:       qt6qml(QtQuick.Layouts)
Requires:       qt6qml(QtQuick.Templates)
Requires:       qt6qml(QtQuick.Window)

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
Requires:       hicolor-icon-theme

%description
%{summary}.

%package libs
Summary:        Libraries for Kwi
License:        (LGPL-2.1-only OR LGPL-3.0-only) AND BSD-2-Clause AND CC-BY-SA-4.0 AND CC0-1.0 AND MIT
# libghostty-vt symbol versioning doesn't include enum information
Requires:       libghostty-vt%{?_isa} >= %{ghvt_minver}

%description libs
%{summary}.

%package part
Summary:        KPart for Kwi
License:        LGPL-2.1-only OR LGPL-3.0-only
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description part
%{summary}.


%prep
%autosetup -C -p1


%conf
%cmake_kf6


%build
%cmake_build


%install
%cmake_install

%find_lang %{name}
%find_lang %{name}-terminal

# Delete useless unversioned solink file
rm %{buildroot}%{_libdir}/lib%{name}-terminal.so


%files -f %{name}.lang
%license LICENSES/*
%doc README.md
%{_kf6_bindir}/%{name}
%{_kf6_datadir}/applications/%{rdnn_name}.desktop
%{_kf6_datadir}/icons/hicolor/*/apps/%{rdnn_name}.*
%{_kf6_datadir}/config.kcfg/%{name}.kcfg
%{_kf6_datadir}/knotifications6/%{name}.notifyrc
%{_kf6_metainfodir}/%{rdnn_name}.metainfo.xml


%files libs -f %{name}-terminal.lang
%license LICENSES/*
%{_kf6_libdir}/lib%{name}-terminal.so.%{version}
%{_kf6_qmldir}/org/kde/%{name}/terminal/
%{_kf6_datadir}/%{name}/


%files part
%{_kf6_plugindir}/parts/%{name}part.so


%changelog
* Wed Dec 23 2026 Neal Gompa <ngompa@fedoraproject.org> - 0.3.0-3
- Drop unneeded extra option to cmake

* Tue Dec 22 2026 Neal Gompa <ngompa@fedoraproject.org> - 0.3.0-2
- Add versioned dependency on libghostty-vt

* Tue Dec 22 2026 Steve Cossette <farchord@gmail.com> - 0.3.0-1
- 0.3.0

* Fri Dec 11 2026 Steve Cossette <farchord@gmail.com> - 0.2.0-2
- Added qml runtime requirements

* Wed Dec 09 2026 Neal Gompa <ngompa@fedoraproject.org> - 0.2.0-1
- Initial package (rhbz#2595475)
