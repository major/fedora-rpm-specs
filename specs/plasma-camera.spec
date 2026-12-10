Name:          plasma-camera
Version:       26.12.0
Release:       1%{?dist}
License:       BSD-3-Clause AND GPL-2.0-or-later AND CC0-1.0 AND GPL-3.0-or-later
Summary:       Camera application for Plasma Mobile
URL:           https://apps.kde.org/plasma.camera/

Source0:       https://download.kde.org/%{stable_kf6}/release-service/%{version}/src/%{name}-%{version}.tar.xz

# Upstream

# libcamera does not currently build on these architectures
ExcludeArch: s390x ppc64le

BuildRequires: extra-cmake-modules
BuildRequires: gcc-c++
BuildRequires: kf6-rpm-macros
BuildRequires: desktop-file-utils
BuildRequires: libappstream-glib

BuildRequires: cmake(Qt6Core)
BuildRequires: cmake(Qt6Quick)
BuildRequires: cmake(Qt6Test)
BuildRequires: cmake(Qt6Gui)
BuildRequires: cmake(Qt6Svg)
BuildRequires: cmake(Qt6QuickControls2)
BuildRequires: cmake(Qt6Widgets)
BuildRequires: cmake(Qt6Sensors)
BuildRequires: cmake(Qt6Multimedia)

BuildRequires: cmake(KF6Kirigami)
BuildRequires: cmake(KF6CoreAddons)
BuildRequires: cmake(KF6I18n)
BuildRequires: cmake(KF6Config)

BuildRequires: pkgconfig(libcamera)
BuildRequires: pkgconfig(exiv2)

%description
%{summary}.
It supports different resolutions, different white balance modes and
switching between different camera devices.


%prep
%autosetup -p1


%build
%cmake_kf6
%cmake_build


%install
%cmake_install
%find_lang %{name} --with-man --with-qt --all-name

%check
desktop-file-validate %{buildroot}%{_kf6_datadir}/applications/org.kde.plasma.camera.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/*.appdata.xml

%files -f %{name}.lang
%license LICENSES/*
%{_bindir}/plasma-camera
%{_kf6_datadir}/applications/org.kde.plasma.camera.desktop
%{_metainfodir}/org.kde.plasma.camera.appdata.xml
%{_kf6_datadir}/config.kcfg/plasma-camera.kcfg

%changelog
* Wed Dec 09 2026 Steve Cossette <farchord@gmail.com> - 26.12.0-1
- 26.12.0

* Fri Nov 27 2026 Steve Cossette <farchord@gmail.com> - 26.11.90-1
- 26.11.90

* Sun Nov 15 2026 Steve Cossette <farchord@gmail.com> - 26.11.80-1
- 26.11.80

* Sun Nov 08 2026 Steve Cossette <farchord@gmail.com> - 26.08.3-1
- 26.08.3

* Mon Nov 09 2026 Steve Cossette <farchord@gmail.com> - 26.08.2-2
- Bump for libcamera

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

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 26.04.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Tue Jun 30 2026 Steve Cossette <farchord@gmail.com> - 26.04.3-1
- 26.04.3

* Wed Jun 03 2026 Steve Cossette <farchord@gmail.com> - 26.04.2-1
- 26.04.2

* Wed May 06 2026 Steve Cossette <farchord@gmail.com> - 26.04.1-1
- 26.04.1

* Sat Apr 11 2026 Steve Cossette <farchord@gmail.com> - 26.04.0-1
- 26.04.0

* Mon Mar 16 2026 Steve Cossette <farchord@gmail.com> - 26.03.80-1
- 26.03.80

* Mon Feb 02 2026 Steve Cossette <farchord@gmail.com> - 2.1.1-4
- Rebuild for new libcamera

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Dec 15 2025 Adam Williamson <awilliam@redhat.com> - 2.1.1-2
- Rebuild for new libcamera soname

* Mon Dec 08 2025 Steve Cossette <farchord@gmail.com> - 2.1.1-1
- 2.1.1

* Fri Nov 07 2025 Steve Cossette <farchord@gmail.com> - 2.1.0-1
- 2.1.0

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Jul 08 2025 Steve Cossette <farchord@gmail.com> - 2.0.0-2
- Added excludearch, libcamera doesn't build on ppc and s390x

* Tue Jul 08 2025 Steve Cossette <farchord@gmail.com> - 2.0.0-1
- 2.0.0

* Mon Jan 20 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.0^20240615.212920.2b92073-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Mon Jun 17 2024 Steve Cossette <farchord@gmail.com> - 1.0^2b92073.20240615.212920
- Initial Release
