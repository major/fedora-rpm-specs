%global upstream_name union

Name:           plasma-union
Version:        6.8.4
Release:        2%{?dist}
Summary:        A Qt style supporting both QtQuick and QtWidgets

License:        BSD-2-Clause AND CC0-1.0 AND GPL-2.0-only AND GPL-3.0-only AND LGPL-2.0-or-later AND LGPL-2.1-only AND LGPL-3.0-only AND MIT
URL:            https://invent.kde.org/plasma/union

Source0: http://download.kde.org/%{stable_kf6}/plasma/%{maj_ver_kf6}.%{min_ver_kf6}.%{bug_ver_kf6}/%{upstream_name}-%{version}.tar.xz
Source1: http://download.kde.org/%{stable_kf6}/plasma/%{maj_ver_kf6}.%{min_ver_kf6}.%{bug_ver_kf6}/%{upstream_name}-%{version}.tar.xz.sig

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  kf6-rpm-macros
BuildRequires:  extra-cmake-modules

BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6ShaderTools)
BuildRequires:  cmake(Qt6Widgets)
BuildRequires:  cmake(Qt6DBus)

BuildRequires:  cmake(KF6Kirigami)
BuildRequires:  cmake(KF6CoreAddons)
BuildRequires:  cmake(KF6GuiAddons)
BuildRequires:  cmake(KF6IconThemes)
BuildRequires:  cmake(KF6ColorScheme)
BuildRequires:  cmake(KF6KirigamiPlatform)
BuildRequires:  cmake(KF6Config)

BuildRequires:  cmake(Breeze)
BuildRequires:  cmake(cxx-rust-cssparser)

%description
%{summary}.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -n %{upstream_name}-%{version} -p1


%build
%cmake_kf6 -DBUILD_OUTPUT_QTWIDGETS=ON
%cmake_build


%install
%cmake_install


%files
%license LICENSES/*
%doc README.md
%{_kf6_bindir}/union-styletool
%{_kf6_bindir}/union-ruleinspector
%{_kf6_libdir}/libUnion.so.6
%{_kf6_libdir}/libUnionQuickImpl.so.6
%{_kf6_libdir}/libUnionQuickStyle.so.6
%{_kf6_libdir}/libUnion.so.%{version}
%{_kf6_libdir}/libUnionQuickImpl.so.%{version}
%{_kf6_libdir}/libUnionQuickStyle.so.%{version}
%{_kf6_qtplugindir}/kf6/kirigami/platform/org.kde.union.so
%{_kf6_qtplugindir}/styles/UnionWidgetsStyle.so
%{_kf6_qtplugindir}/union/
%{_kf6_qmldir}/org/kde/union/
%{_kf6_qmldir}/org/kde/kirigami/styles/org.kde.union/
%{_kf6_datadir}/qlogging-categories6/union.categories
%{_kf6_datadir}/union/
%{_kf6_datadir}/kstyle/themes/union.themerc


%files devel
%{_includedir}/union/
%{_kf6_libdir}/cmake/Union/
%{_kf6_libdir}/libUnion.so

%changelog
* Tue Dec 08 2026 Jan Grulich <jgrulich@redhat.com> - 6.8.4-2
- Rebuild (qt6)

* Tue Dec 01 2026 Steve Cossette <farchord@gmail.com> - 6.8.4-1
- 6.8.4

* Thu Nov 12 2026 Steve Cossette <farchord@gmail.com> - 6.8.3-1
- 6.8.3

* Tue Oct 27 2026 Steve Cossette <steve@ninjasinpajamas.com> - 6.8.2-1
- 6.8.2

* Fri Oct 23 2026 Jan Grulich <jgrulich@redhat.com> - 6.8.1-2
- Rebuild (qt6)

* Tue Oct 20 2026 Steve Cossette <steve@ninjasinpajamas.com> - 6.8.1-1
- 6.8.1

* Fri Oct 09 2026 Steve Cossette <farchord@gmail.com> - 6.8.0-1
- 6.8.0

* Thu Sep 24 2026 Steve Cossette <farchord@gmail.com> - 6.7.91-1
- 6.7.91

* Thu Sep 10 2026 Steve Cossette <farchord@gmail.com> - 6.7.90-1
- 6.7.90

* Tue Sep 08 2026 Steve Cossette <farchord@gmail.com> - 6.7.5-1
- 6.7.5

* Tue Aug 04 2026 Steve Cossette <farchord@gmail.com> - 6.7.4-1
- 6.7.4

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 6.7.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Tue Jul 14 2026 Steve Cossette <farchord@gmail.com> - 6.7.3-1
- 6.7.3

* Wed Jul 01 2026 Steve Cossette <farchord@gmail.com> - 6.7.2-1
- 6.7.2

* Tue Jun 23 2026 Steve Cossette <farchord@gmail.com> - 6.7.1-1
- 6.7.1

* Thu Jun 11 2026 Steve Cossette <farchord@gmail.com> - 6.7.0-1
- 6.7.0

* Fri May 29 2026 Steve Cossette <farchord@gmail.com> - 6.6.91-1
- 6.6.91

* Tue May 12 2026 Steve Cossette <farchord@gmail.com> - 6.6.90-1
- Initial Release
