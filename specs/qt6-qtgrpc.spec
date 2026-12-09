
%global qt_module qtgrpc

#global unstable 0
%if 0%{?unstable}
%global prerelease rc
%endif

%global examples 1

Summary: Qt6 - Support for using gRPC and Protobuf
Name:    qt6-%{qt_module}
Version: 6.12.1
Release: 1%{?dist}

License: LGPL-3.0-only OR GPL-3.0-only WITH Qt-GPL-exception-1.0
Url:     http://www.qt.io
%global  majmin %(echo %{version} | cut -d. -f1-2)
%global  qt_version %(echo %{version} | cut -d~ -f1)

%if 0%{?unstable}
Source0: https://download.qt.io/development_releases/qt/%{majmin}/%{qt_version}/submodules/%{qt_module}-everywhere-src-%{qt_version}-%{prerelease}.tar.xz
%else
Source0: https://download.qt.io/official_releases/qt/%{majmin}/%{version}/submodules/%{qt_module}-everywhere-src-%{version}.tar.xz
%endif

# filter plugin provides
%global __provides_exclude_from ^%{_qt6_plugindir}/.*\\.so$

BuildRequires: gcc-c++
BuildRequires: cmake
BuildRequires: ninja-build
BuildRequires: qt6-qtbase-devel >= %{version}
BuildRequires: qt6-qtdeclarative-devel >= %{version}
%if 0%{?examples}
BuildRequires: cmake(absl)
%endif
BuildRequires: pkgconfig(grpc++)
BuildRequires: pkgconfig(libprotobuf-c)
BuildRequires: pkgconfig(protobuf)
BuildRequires: zlib-static

BuildRequires: qt6-qtbase-private-devel
%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}

%description
Protocol Buffers (Protobuf) is a cross-platform data format used to
serialize structured data. gRPC provides a remote procedure call
framework based on Protobuf. Qt provides tooling and classes to
use these technologies.

%package devel
Summary: Development files for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: qt6-qtbase-devel%{?_isa}
Requires: pkgconfig(grpc++)
Requires: pkgconfig(protobuf)
%description devel
%{summary}.

%if 0%{?examples}
%package examples
Summary: Programming examples for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}
%description examples
%{summary}.
%endif

%prep
%autosetup -n %{qt_module}-everywhere-src-%{qt_version}%{?unstable:-%{prerelease}} -p1


%build
%cmake_qt6 \
    -DQT_BUILD_EXAMPLES:BOOL=%{?examples:ON}%{!?examples:OFF} \
    -DQT_INSTALL_EXAMPLES_SOURCES=%{?examples:ON}%{!?examples:OFF}

%cmake_build


%install
%cmake_install

# Tests not cleaned properly in EPEL
rm -rf %{buildroot}/usr/tests/

%files
%license LICENSES/GPL* LICENSES/LGPL*
%{_qt6_archdatadir}/sbom/%{qt_module}-%{qt_version}.spdx
%{_qt6_libdir}/libQt6Grpc.so.6*
%{_qt6_libdir}/libQt6Protobuf.so.6*
%{_qt6_libdir}/libQt6ProtobufQtCoreTypes.so.6*
%{_qt6_libdir}/libQt6ProtobufQtGuiTypes.so.6*
%{_qt6_libdir}/libQt6ProtobufWellKnownTypes.so.6*
%{_qt6_libdir}/libQt6GrpcQuick.so.6*
%{_qt6_libdir}/libQt6ProtobufQuick.so.6*
%{_qt6_archdatadir}/qml/QtGrpc
%{_qt6_archdatadir}/qml/QtProtobuf

%files devel
%{_qt6_archdatadir}/mkspecs/modules/*.pri
%{_qt6_headerdir}/QtGrpc/
%{_qt6_headerdir}/QtProtobuf/
%{_qt6_headerdir}/QtProtobufQtCoreTypes/
%{_qt6_headerdir}/QtProtobufQtGuiTypes/
%{_qt6_headerdir}/QtProtobufWellKnownTypes/
%{_qt6_headerdir}/QtGrpcQuick
%{_qt6_headerdir}/QtProtobufQuick
%{_qt6_libdir}/libQt6Grpc.so
%{_qt6_libdir}/libQt6Protobuf.so
%{_qt6_libdir}/libQt6ProtobufQtCoreTypes.so
%{_qt6_libdir}/libQt6ProtobufQtGuiTypes.so
%{_qt6_libdir}/libQt6ProtobufWellKnownTypes.so
%{_qt6_libdir}/libQt6Grpc.prl
%{_qt6_libdir}/libQt6Protobuf.prl
%{_qt6_libdir}/libQt6ProtobufWellKnownTypes.prl
%{_qt6_libdir}/libQt6ProtobufQtCoreTypes.prl
%{_qt6_libdir}/libQt6ProtobufQtGuiTypes.prl
%{_qt6_libdir}/libQt6GrpcQuick.so
%{_qt6_libdir}/libQt6GrpcQuick.prl
%{_qt6_libdir}/libQt6ProtobufQuick.so
%{_qt6_libdir}/libQt6ProtobufQuick.prl
%dir %{_qt6_libdir}/cmake/Qt6Grpc/
%dir %{_qt6_libdir}/cmake/Qt6GrpcPrivate
%dir %{_qt6_libdir}/cmake/Qt6GrpcQuick
%dir %{_qt6_libdir}/cmake/Qt6GrpcQuickPrivate
%dir %{_qt6_libdir}/cmake/Qt6GrpcTools/
%dir %{_qt6_libdir}/cmake/Qt6Protobuf/
%dir %{_qt6_libdir}/cmake/Qt6ProtobufPrivate
%dir %{_qt6_libdir}/cmake/Qt6ProtobufQtCoreTypes/
%dir %{_qt6_libdir}/cmake/Qt6ProtobufQtCoreTypesPrivate
%dir %{_qt6_libdir}/cmake/Qt6ProtobufQtGuiTypes/
%dir %{_qt6_libdir}/cmake/Qt6ProtobufQtGuiTypesPrivate
%dir %{_qt6_libdir}/cmake/Qt6ProtobufQuick
%dir %{_qt6_libdir}/cmake/Qt6ProtobufQuickPrivate
%dir %{_qt6_libdir}/cmake/Qt6ProtobufTools/
%dir %{_qt6_libdir}/cmake/Qt6ProtobufWellKnownTypes/
%dir %{_qt6_libdir}/cmake/Qt6ProtobufWellKnownTypesPrivate
%dir %{_qt6_libdir}/cmake/Qt6Qml/QmlPlugins
%{_qt6_libdir}/cmake/Qt6/*.cmake
%{_qt6_libdir}/cmake/Qt6BuildInternals/StandaloneTests/QtGrpcTestsConfig.cmake
%{_qt6_libdir}/cmake/Qt6Grpc/*.cmake
%{_qt6_libdir}/cmake/Qt6GrpcPrivate/*.cmake
%{_qt6_libdir}/cmake/Qt6GrpcQuick/*.cmake
%{_qt6_libdir}/cmake/Qt6GrpcQuickPrivate/*.cmake
%{_qt6_libdir}/cmake/Qt6GrpcTools/*.cmake
%{_qt6_libdir}/cmake/Qt6Protobuf/*.cmake*
%{_qt6_libdir}/cmake/Qt6ProtobufPrivate/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufQtCoreTypes/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufQtCoreTypesPrivate/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufQtGuiTypes/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufQtGuiTypesPrivate/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufQuick/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufQuickPrivate/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufTools/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufWellKnownTypes/*.cmake
%{_qt6_libdir}/cmake/Qt6ProtobufWellKnownTypesPrivate/*.cmake
%{_qt6_libdir}/cmake/Qt6Qml/QmlPlugins/*.cmake
%{_qt6_libdir}/qt6/metatypes/qt6*_metatypes.json
%{_qt6_libdir}/qt6/modules/*.json
%{_qt6_libdir}/pkgconfig/*.pc
%{_qt6_libexecdir}/qtgrpcgen
%{_qt6_libexecdir}/qtprotobufgen

%if 0%{?examples}
%files examples
%{_qt6_examplesdir}/
%endif

%changelog
* Thu Dec 03 2026 Jan Grulich <jgrulich@redhat.com> - 6.12.1-1
- 6.12.1

* Thu Nov 05 2026 Neil Hanlon <neil@shrug.pw> - 6.12.0-2
- Rebuild for grpc 1.75.1

* Mon Oct 19 2026 Jan Grulich <jgrulich@redhat.com> - 6.12.0-1
- 6.12.0

* Fri Sep 25 2026 Benjamin A. Beasley <code@musicinmybrain.net> - 6.11.2-2
- Rebuilt for abseil-cpp 20260817.0

* Fri Aug 21 2026 Jan Grulich <jgrulich@redhat.com> - 6.11.2-1
- 6.11.2

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 6.11.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 24 2026 Benjamin A. Beasley <code@musicinmybrain.net> - 6.11.1-2
- Rebuilt for abseil-cpp 20260526.0

* Tue May 12 2026 Jan Grulich <jgrulich@redhat.com> - 6.11.1-1
- Update to 6.11.1

* Mon Apr 13 2026 Jan Grulich <jgrulich@redhat.com> - 6.11.0-1
- 6.11.0

* Tue Mar 31 2026 Jan Grulich <jgrulich@redhat.com> - 6.10.3-1
- 6.10.3

* Mon Feb 09 2026 Jan Grulich <jgrulich@redhat.com> - 6.10.2-1
- 6.10.2

* Wed Jan 28 2026 Benjamin A. Beasley <code@musicinmybrain.net> - 6.10.1-3
- Rebuilt for abseil-cpp 20260107.0

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 6.10.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Thu Nov 20 2025 Jan Grulich <jgrulich@redhat.com> - 6.10.1-1
- 6.10.1

* Tue Oct 07 2025 Jan Grulich <jgrulich@redhat.com> - 6.10.0-1
- 6.10.0

* Thu Sep 25 2025 Jan Grulich <jgrulich@redhat.com> - 6.10.0~rc-1
- 6.10.0 RC

* Mon Sep 08 2025 Benjamin A. Beasley <code@musicinmybrain.net> - 6.9.2-2
- Rebuilt for abseil-cpp 20250814.0

* Thu Aug 28 2025 Jan Grulich <jgrulich@redhat.com> - 6.9.2-1
- 6.9.2

* Mon Aug 04 2025 Jan Grulich <jgrulich@redhat.com> - 6.9.1-3
- Add the missing linking of CorePrivate to GrpcQuick module

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 6.9.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Mon Jun 02 2025 Jan Grulich <jgrulich@redhat.com> - 6.9.1-1
- 6.9.1

* Mon May 26 2025 Benjamin A. Beasley <code@musicinmybrain.net> - 6.9.0-3
- Rebuilt for abseil-cpp 20250512.0

* Thu May 15 2025 Benjamin A. Beasley <code@musicinmybrain.net> - 6.9.0-2
- Add direct build dependency on abseil-cpp

* Wed Apr 02 2025 Jan Grulich <jgrulich@redhat.com> - 6.9.0-1
- 6.9.0

* Mon Mar 24 2025 Jan Grulich <jgrulich@redhat.com> - 6.9.0~rc-1
- 6.9.0 RC

* Fri Jan 31 2025 Jan Grulich <jgrulich@redhat.com> - 6.8.2-1
- 6.8.2

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 6.8.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Dec 05 2024 Jan Grulich <jgrulich@redhat.com> - 6.8.1-2
- Move Software Bill of Materials from -devel

* Thu Nov 28 2024 Jan Grulich <jgrulich@redhat.com> - 6.8.1-1
- 6.8.1

* Fri Oct 11 2024 Jan Grulich <jgrulich@redhat.com> - 6.8.0-1
- 6.8.0

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 6.7.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Mon Jul 01 2024 Jan Grulich <jgrulich@redhat.com> - 6.7.2-1
- 6.7.2

* Tue May 21 2024 Jan Grulich <jgrulich@redhat.com> - 6.7.1-1
- 6.7.1

* Tue Apr 02 2024 Jan Grulich <jgrulich@redhat.com> - 6.7.0-1
- 6.7.0

* Mon Feb 19 2024 Jan Grulich <jgrulich@redhat.com> - 6.6.2-2
- Examples: also install source files

* Thu Feb 15 2024 Jan Grulich <jgrulich@redhat.com> - 6.6.2-1
- 6.6.2

* Sun Feb 04 2024 Benjamin A. Beasley <code@musicinmybrain.net> - 6.6.1-3
- Rebuilt for abseil-cpp-20240116.0

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 6.6.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Mon Jan 22 2024 Jan Grulich <jgrulich@redhat.com> - 6.6.1-1
- Imported into Fedora based on request from Cajus Pollmeier

* Thu Jan 18 2024 Cajus Pollmeier <pollmeier@gonicus.de> - 6.6.1-1
- 6.6.1

