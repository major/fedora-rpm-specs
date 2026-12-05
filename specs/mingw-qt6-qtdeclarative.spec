%{?mingw_package_header}

# Disable debuginfo subpackages
%undefine _debugsource_packages

%global qt_module qtdeclarative
#global pre rc

#global commit dd1d6b56271caf3f90e536b3ad9dab58c873f202
#global shortcommit %(c=%{commit}; echo ${c:0:7})

%if 0%{?commit:1}
%global source_folder %{qt_module}-%{commit}
%else
%global source_folder %{qt_module}-everywhere-src-%{qt_version}%{?pre:-%{pre}}
%endif

# first two digits of version
%define release_version %(echo %{version} | awk -F. '{print $1"."$2}')
%define qt_version %(echo %{version} | cut -d~ -f1)

Name:           mingw-qt6-%{qt_module}
Version:        6.12.1
Release:        1%{?dist}
Summary:        Qt6 for Windows - QtDeclarative component

License:        LGPL-3.0-only OR GPL-3.0-only WITH Qt-GPL-exception-1.0
URL:            http://qt.io/

%if 0%{?commit:1}
Source0:        https://github.com/qt/%{qt_module}/archive/%{commit}/%{qt_module}-everywhere-src-%{commit}.tar.gz
%else
Source0:        http://download.qt.io/%{?pre:development}%{?!pre:official}_releases/qt/%{release_version}/%{qt_version}%{?pre:-%pre}/submodules/%{qt_module}-everywhere-src-%{qt_version}%{?pre:-%pre}.tar.xz
%endif

# Add qt6 suffix to tools to avoid collision with qt5 tools
Patch0:         qtdeclarative-qt6-suffix.patch

# Upstream patches

BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  perl-interpreter
BuildRequires:  qt6-qtdeclarative-devel = %{version}

BuildRequires:  mingw32-filesystem >= 96
BuildRequires:  mingw32-gcc-c++
BuildRequires:  mingw32-qt6-qtbase = %{version}
BuildRequires:  mingw32-qt6-qtshadertools = %{version}
BuildRequires:  mingw32-qt6-qtsvg = %{version}

BuildRequires:  mingw64-filesystem >= 96
BuildRequires:  mingw64-gcc-c++
BuildRequires:  mingw64-qt6-qtbase = %{version}
BuildRequires:  mingw64-qt6-qtshadertools = %{version}
BuildRequires:  mingw64-qt6-qtsvg = %{version}

%description
This package contains the Qt software toolkit for developing
cross-platform applications.

This is the Windows version of Qt, for use in conjunction with the
Fedora Windows cross-compiler.


# Win32
%package -n mingw32-qt6-%{qt_module}
Summary:        Qt6 for Windows - QtDeclarative component
# Dependency for host tools
Requires:       qt6-qtdeclarative-devel = %{version}
Obsoletes:      mingw32-qt6-qtquickcontrols2 < 6.2.0-0.1.rc
Provides:       mingw32-qt6-qtquickcontrols2 = %{version}-%{release}
BuildArch:      noarch

%description -n mingw32-qt6-%{qt_module}
This package contains the Qt software toolkit for developing
cross-platform applications.

This is the 32-bit Windows version of Qt, for use in conjunction with the
Fedora Windows cross-compiler.


# Win64
%package -n mingw64-qt6-%{qt_module}
Summary:        Qt for Windows - QtDeclarative component
# Dependency for host tools
Requires:       qt6-qtdeclarative-devel = %{version}
Obsoletes:      mingw64-qt6-qtquickcontrols2 < 6.2.0-0.1.rc
Provides:       mingw64-qt6-qtquickcontrols2 = %{version}-%{release}
BuildArch:      noarch

%description -n mingw64-qt6-%{qt_module}
This package contains the Qt software toolkit for developing
cross-platform applications.

This is the 64-bit Windows version of Qt, for use in conjunction with the
Fedora Windows cross-compiler.


%{?mingw_debug_package}


%prep
%autosetup -p1 -n %{source_folder}


%build
export MINGW32_CXXFLAGS="%{mingw32_cflags} -msse2"
export MINGW64_CXXFLAGS="%{mingw64_cflags} -msse2"
%mingw_cmake -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo
%mingw_ninja


%install
%mingw_ninja_install

rm -rf %{buildroot}%{mingw32_libdir}/objects-RelWithDebInfo/QmlTypeRegistrarPrivate_resources_1/.rcc/qrc_jsRootMetaTypes_init.cpp.obj
rm -rf %{buildroot}%{mingw64_libdir}/objects-RelWithDebInfo/QmlTypeRegistrarPrivate_resources_1/.rcc/qrc_jsRootMetaTypes_init.cpp.obj
rm -rf %{buildroot}%{mingw32_libdir}/objects-RelWithDebInfo/QmlTypeRegistrarPrivate_resources_1/.qt/rcc/qrc_jsRootMetaTypes_init.cpp.obj
rm -rf %{buildroot}%{mingw64_libdir}/objects-RelWithDebInfo/QmlTypeRegistrarPrivate_resources_1/.qt/rcc/qrc_jsRootMetaTypes_init.cpp.obj


# Win32
%files -n mingw32-qt6-%{qt_module}
%license LICENSES/*GPL*
%{mingw32_bindir}/Qt6LabsAnimation.dll
%{mingw32_bindir}/Qt6LabsFolderListModel.dll
%{mingw32_bindir}/Qt6LabsQmlModels.dll
%{mingw32_bindir}/Qt6LabsPlatform.dll
%{mingw32_bindir}/Qt6LabsSettings.dll
%{mingw32_bindir}/Qt6LabsSharedImage.dll
%{mingw32_bindir}/Qt6LabsStyleKit.dll
%{mingw32_bindir}/Qt6LabsStyleKitImpl.dll
%{mingw32_bindir}/Qt6LabsSynchronizer.dll
%{mingw32_bindir}/Qt6LabsWavefrontMesh.dll
%{mingw32_bindir}/Qt6Qml.dll
%{mingw32_bindir}/Qt6QmlCompiler.dll
%{mingw32_bindir}/Qt6QmlCore.dll
%{mingw32_bindir}/Qt6QmlDesignSupport.dll
%{mingw32_bindir}/Qt6QmlLocalStorage.dll
%{mingw32_bindir}/Qt6QmlMeta.dll
%{mingw32_bindir}/Qt6QmlModels.dll
%{mingw32_bindir}/Qt6QmlNetwork.dll
%{mingw32_bindir}/Qt6QmlWorkerScript.dll
%{mingw32_bindir}/Qt6QmlXmlListModel.dll
%{mingw32_bindir}/Qt6Quick.dll
%{mingw32_bindir}/Qt6QuickControls2.dll
%{mingw32_bindir}/Qt6QuickControls2Basic.dll
%{mingw32_bindir}/Qt6QuickControls2BasicStyleImpl.dll
%{mingw32_bindir}/Qt6QuickControls2FluentWinUI3.dll
%{mingw32_bindir}/Qt6QuickControls2FluentWinUI3StyleImpl.dll
%{mingw32_bindir}/Qt6QuickControls2Fusion.dll
%{mingw32_bindir}/Qt6QuickControls2FusionStyleImpl.dll
%{mingw32_bindir}/Qt6QuickControls2Imagine.dll
%{mingw32_bindir}/Qt6QuickControls2ImagineStyleImpl.dll
%{mingw32_bindir}/Qt6QuickControls2Impl.dll
%{mingw32_bindir}/Qt6QuickControls2Material.dll
%{mingw32_bindir}/Qt6QuickControls2MaterialStyleImpl.dll
%{mingw32_bindir}/Qt6QuickControls2Native.dll
%{mingw32_bindir}/Qt6QuickControls2Universal.dll
%{mingw32_bindir}/Qt6QuickControls2UniversalStyleImpl.dll
%{mingw32_bindir}/Qt6QuickControls2Windows.dll
%{mingw32_bindir}/Qt6QuickControls2WindowsStyleImpl.dll
%{mingw32_bindir}/Qt6QuickDialogs2.dll
%{mingw32_bindir}/Qt6QuickDialogs2QuickImpl.dll
%{mingw32_bindir}/Qt6QuickDialogs2Utils.dll
%{mingw32_bindir}/Qt6QuickEffects.dll
%{mingw32_bindir}/Qt6QuickLayouts.dll
%{mingw32_bindir}/Qt6QuickNativeStyle.dll
%{mingw32_bindir}/Qt6QuickParticles.dll
%{mingw32_bindir}/Qt6QuickShapes.dll
%{mingw32_bindir}/Qt6QuickShapesDesignHelpers.dll
%{mingw32_bindir}/Qt6QuickTemplates2.dll
%{mingw32_bindir}/Qt6QuickTest.dll
%{mingw32_bindir}/Qt6QuickVectorImage.dll
%{mingw32_bindir}/Qt6QuickVectorImageGenerator.dll
%{mingw32_bindir}/Qt6QuickVectorImageHelpers.dll
%{mingw32_bindir}/Qt6QuickWidgets.dll
%{mingw32_bindir}/qml-qt6.exe
%{mingw32_bindir}/qmleasing-qt6.exe
%{mingw32_bindir}/qmlpreview-qt6.exe
%{mingw32_bindir}/qmlscene-qt6.exe
%{mingw32_bindir}/qmltestrunner-qt6.exe
%{mingw32_includedir}/qt6/QtLabsAnimation/
%{mingw32_includedir}/qt6/QtLabsFolderListModel/
%{mingw32_includedir}/qt6/QtLabsQmlModels/
%{mingw32_includedir}/qt6/QtLabsPlatform/
%{mingw32_includedir}/qt6/QtLabsSettings/
%{mingw32_includedir}/qt6/QtLabsSharedImage/
%{mingw32_includedir}/qt6/QtLabsStyleKit/
%{mingw32_includedir}/qt6/QtLabsStyleKitImpl/
%{mingw32_includedir}/qt6/QtLabsSynchronizer/
%{mingw32_includedir}/qt6/QtLabsWavefrontMesh/
%{mingw32_includedir}/qt6/QtPacketProtocol/
%{mingw32_includedir}/qt6/QtQml/
%{mingw32_includedir}/qt6/QtQmlCompiler/
%{mingw32_includedir}/qt6/QtQmlCore/
%{mingw32_includedir}/qt6/QtQmlDebug/
%{mingw32_includedir}/qt6/QtQmlDesignSupport/
%{mingw32_includedir}/qt6/QtQmlDom/
%{mingw32_includedir}/qt6/QtQmlFormat/
%{mingw32_includedir}/qt6/QtQmlIntegration/
%{mingw32_includedir}/qt6/QtQmlLint/
%{mingw32_includedir}/qt6/QtQmlLocalStorage/
%{mingw32_includedir}/qt6/QtQmlMeta/
%{mingw32_includedir}/qt6/QtQmlModels/
%{mingw32_includedir}/qt6/QtQmlNetwork/
%{mingw32_includedir}/qt6/QtQmlPreview/
%{mingw32_includedir}/qt6/QtQmlToolingSettings/
%{mingw32_includedir}/qt6/QtQmlTypeRegistrar/
%{mingw32_includedir}/qt6/QtQmlWorkerScript/
%{mingw32_includedir}/qt6/QtQmlXmlListModel/
%{mingw32_includedir}/qt6/QtQmltc/
%{mingw32_includedir}/qt6/QtQuick/
%{mingw32_includedir}/qt6/QtQuickControls2/
%{mingw32_includedir}/qt6/QtQuickControls2Basic/
%{mingw32_includedir}/qt6/QtQuickControls2BasicStyleImpl/
%{mingw32_includedir}/qt6/QtQuickControls2FluentWinUI3/
%{mingw32_includedir}/qt6/QtQuickControls2FluentWinUI3StyleImpl/
%{mingw32_includedir}/qt6/QtQuickControls2Fusion/
%{mingw32_includedir}/qt6/QtQuickControls2FusionStyleImpl/
%{mingw32_includedir}/qt6/QtQuickControls2Imagine/
%{mingw32_includedir}/qt6/QtQuickControls2ImagineStyleImpl
%{mingw32_includedir}/qt6/QtQuickControls2Impl/
%{mingw32_includedir}/qt6/QtQuickControls2Material/
%{mingw32_includedir}/qt6/QtQuickControls2MaterialStyleImpl/
%{mingw32_includedir}/qt6/QtQuickControls2Native/
%{mingw32_includedir}/qt6/QtQuickControls2Universal/
%{mingw32_includedir}/qt6/QtQuickControls2UniversalStyleImpl/
%{mingw32_includedir}/qt6/QtQuickControls2Windows/
%{mingw32_includedir}/qt6/QtQuickControls2WindowsStyleImpl/
%{mingw32_includedir}/qt6/QtQuickControlsTestUtils/
%{mingw32_includedir}/qt6/QtQuickDialogs2/
%{mingw32_includedir}/qt6/QtQuickDialogs2QuickImpl/
%{mingw32_includedir}/qt6/QtQuickDialogs2Utils/
%{mingw32_includedir}/qt6/QtQuickEffects/
%{mingw32_includedir}/qt6/QtQuickLayouts/
%{mingw32_includedir}/qt6/QtQuickNativeStyle/
%{mingw32_includedir}/qt6/QtQuickParticles/
%{mingw32_includedir}/qt6/QtQuickShapes/
%{mingw32_includedir}/qt6/QtQuickShapesDesignHelpers/
%{mingw32_includedir}/qt6/QtQuickTemplates2/
%{mingw32_includedir}/qt6/QtQuickTest/
%{mingw32_includedir}/qt6/QtQuickTestUtils/
%{mingw32_includedir}/qt6/QtQuickVectorImage/
%{mingw32_includedir}/qt6/QtQuickVectorImageGenerator/
%{mingw32_includedir}/qt6/QtQuickVectorImageHelpers/
%{mingw32_includedir}/qt6/QtQuickWidgets/
%{mingw32_libdir}/Qt6LabsAnimation.prl
%{mingw32_libdir}/Qt6LabsFolderListModel.prl
%{mingw32_libdir}/Qt6LabsQmlModels.prl
%{mingw32_libdir}/Qt6LabsPlatform.prl
%{mingw32_libdir}/Qt6LabsSettings.prl
%{mingw32_libdir}/Qt6LabsSharedImage.prl
%{mingw32_libdir}/Qt6LabsStyleKit.prl
%{mingw32_libdir}/Qt6LabsStyleKitImpl.prl
%{mingw32_libdir}/Qt6LabsSynchronizer.prl
%{mingw32_libdir}/Qt6LabsWavefrontMesh.prl
%{mingw32_libdir}/Qt6PacketProtocol.prl
%{mingw32_libdir}/Qt6Qml.prl
%{mingw32_libdir}/Qt6QmlCompiler.prl
%{mingw32_libdir}/Qt6QmlCore.prl
%{mingw32_libdir}/Qt6QmlDebug.prl
%{mingw32_libdir}/Qt6QmlDesignSupport.prl
%{mingw32_libdir}/Qt6QmlDom.prl
%{mingw32_libdir}/Qt6QmlFormat.prl
%{mingw32_libdir}/Qt6QmlLint.prl
%{mingw32_libdir}/Qt6QmlLocalStorage.prl
%{mingw32_libdir}/Qt6QmlMeta.prl
%{mingw32_libdir}/Qt6QmlModels.prl
%{mingw32_libdir}/Qt6QmlNetwork.prl
%{mingw32_libdir}/Qt6QmlPreview.prl
%{mingw32_libdir}/Qt6QmlToolingSettings.prl
%{mingw32_libdir}/Qt6QmlTypeRegistrar.prl
%{mingw32_libdir}/Qt6QmlWorkerScript.prl
%{mingw32_libdir}/Qt6QmlXmlListModel.prl
%{mingw32_libdir}/Qt6Qmltc.prl
%{mingw32_libdir}/Qt6Quick.prl
%{mingw32_libdir}/Qt6QuickControls2.prl
%{mingw32_libdir}/Qt6QuickControls2Basic.prl
%{mingw32_libdir}/Qt6QuickControls2BasicStyleImpl.prl
%{mingw32_libdir}/Qt6QuickControls2FluentWinUI3.prl
%{mingw32_libdir}/Qt6QuickControls2FluentWinUI3StyleImpl.prl
%{mingw32_libdir}/Qt6QuickControls2Fusion.prl
%{mingw32_libdir}/Qt6QuickControls2FusionStyleImpl.prl
%{mingw32_libdir}/Qt6QuickControls2Imagine.prl
%{mingw32_libdir}/Qt6QuickControls2ImagineStyleImpl.prl
%{mingw32_libdir}/Qt6QuickControls2Impl.prl
%{mingw32_libdir}/Qt6QuickControls2Material.prl
%{mingw32_libdir}/Qt6QuickControls2MaterialStyleImpl.prl
%{mingw32_libdir}/Qt6QuickControls2Native.prl
%{mingw32_libdir}/Qt6QuickControls2Universal.prl
%{mingw32_libdir}/Qt6QuickControls2UniversalStyleImpl.prl
%{mingw32_libdir}/Qt6QuickControls2Windows.prl
%{mingw32_libdir}/Qt6QuickControls2WindowsStyleImpl.prl
%{mingw32_libdir}/Qt6QuickControlsTestUtils.prl
%{mingw32_libdir}/Qt6QuickDialogs2.prl
%{mingw32_libdir}/Qt6QuickDialogs2QuickImpl.prl
%{mingw32_libdir}/Qt6QuickDialogs2Utils.prl
%{mingw32_libdir}/Qt6QuickEffects.prl
%{mingw32_libdir}/Qt6QuickLayouts.prl
%{mingw32_libdir}/Qt6QuickNativeStyle.prl
%{mingw32_libdir}/Qt6QuickParticles.prl
%{mingw32_libdir}/Qt6QuickShapes.prl
%{mingw32_libdir}/Qt6QuickShapesDesignHelpers.prl
%{mingw32_libdir}/Qt6QuickTemplates2.prl
%{mingw32_libdir}/Qt6QuickTest.prl
%{mingw32_libdir}/Qt6QuickVectorImageGenerator.prl
%{mingw32_libdir}/Qt6QuickVectorImageHelpers.prl
%{mingw32_libdir}/Qt6QuickVectorImage.prl
%{mingw32_libdir}/Qt6QuickTestUtils.prl
%{mingw32_libdir}/Qt6QuickWidgets.prl
%{mingw32_libdir}/cmake/Qt6BuildInternals/
%{mingw32_libdir}/cmake/Qt6LabsAnimation/
%{mingw32_libdir}/cmake/Qt6LabsFolderListModel/
%{mingw32_libdir}/cmake/Qt6LabsQmlModels/
%{mingw32_libdir}/cmake/Qt6LabsPlatform/
%{mingw32_libdir}/cmake/Qt6LabsSettings/
%{mingw32_libdir}/cmake/Qt6LabsSharedImage/
%{mingw32_libdir}/cmake/Qt6LabsStyleKit/
%{mingw32_libdir}/cmake/Qt6LabsStyleKitImpl/
%{mingw32_libdir}/cmake/Qt6LabsSynchronizer/
%{mingw32_libdir}/cmake/Qt6LabsSynchronizerPrivate/
%{mingw32_libdir}/cmake/Qt6LabsWavefrontMesh/
%{mingw32_libdir}/cmake/Qt6PacketProtocolPrivate/
%{mingw32_libdir}/cmake/Qt6Qml/
%{mingw32_libdir}/cmake/Qt6QmlCompiler/
%{mingw32_libdir}/cmake/Qt6QmlCore/
%{mingw32_libdir}/cmake/Qt6QmlDebugPrivate/
%{mingw32_libdir}/cmake/Qt6QmlDesignSupport/
%{mingw32_libdir}/cmake/Qt6QmlDesignSupportPrivate/
%{mingw32_libdir}/cmake/Qt6QmlDomPrivate/
%{mingw32_libdir}/cmake/Qt6QmlIntegration/
%{mingw32_libdir}/cmake/Qt6QmlLintPrivate/
%{mingw32_libdir}/cmake/Qt6QmlLocalStorage/
%{mingw32_libdir}/cmake/Qt6QmlMeta/
%{mingw32_libdir}/cmake/Qt6QmlModels/
%{mingw32_libdir}/cmake/Qt6QmlNetwork/
%{mingw32_libdir}/cmake/Qt6QmlPreviewPrivate/
%{mingw32_libdir}/cmake/Qt6QmlToolingSettingsPrivate/
%{mingw32_libdir}/cmake/Qt6QmlTypeRegistrarPrivate/
%{mingw32_libdir}/cmake/Qt6QmlWorkerScript/
%{mingw32_libdir}/cmake/Qt6QmlXmlListModel/
%{mingw32_libdir}/cmake/Qt6Quick/
%{mingw32_libdir}/cmake/Qt6QuickControls2/
%{mingw32_libdir}/cmake/Qt6QuickControls2Basic/
%{mingw32_libdir}/cmake/Qt6QuickControls2BasicStyleImpl/
%{mingw32_libdir}/cmake/Qt6QuickControls2FluentWinUI3/
%{mingw32_libdir}/cmake/Qt6QuickControls2FluentWinUI3Private/
%{mingw32_libdir}/cmake/Qt6QuickControls2FluentWinUI3StyleImpl/
%{mingw32_libdir}/cmake/Qt6QuickControls2Fusion/
%{mingw32_libdir}/cmake/Qt6QuickControls2FusionStyleImpl/
%{mingw32_libdir}/cmake/Qt6QuickControls2Imagine/
%{mingw32_libdir}/cmake/Qt6QuickControls2ImagineStyleImpl/
%{mingw32_libdir}/cmake/Qt6QuickControls2Impl/
%{mingw32_libdir}/cmake/Qt6QuickControls2Material/
%{mingw32_libdir}/cmake/Qt6QuickControls2MaterialStyleImpl/
%{mingw32_libdir}/cmake/Qt6QuickControls2Native/
%{mingw32_libdir}/cmake/Qt6QuickControls2Universal/
%{mingw32_libdir}/cmake/Qt6QuickControls2UniversalStyleImpl/
%{mingw32_libdir}/cmake/Qt6QuickControls2Windows/
%{mingw32_libdir}/cmake/Qt6QuickControls2WindowsStyleImpl/
%{mingw32_libdir}/cmake/Qt6QuickControlsTestUtilsPrivate/
%{mingw32_libdir}/cmake/Qt6QuickDialogs2/
%{mingw32_libdir}/cmake/Qt6QuickDialogs2QuickImpl/
%{mingw32_libdir}/cmake/Qt6QuickDialogs2Utils/
%{mingw32_libdir}/cmake/Qt6QuickEffectsPrivate/
%{mingw32_libdir}/cmake/Qt6QuickLayouts/
%{mingw32_libdir}/cmake/Qt6QuickNativeStyle/
%{mingw32_libdir}/cmake/Qt6QuickParticles/
%{mingw32_libdir}/cmake/Qt6QuickParticlesPrivate/
%{mingw32_libdir}/cmake/Qt6QuickShapes/
%{mingw32_libdir}/cmake/Qt6QuickShapesPrivate/
%{mingw32_libdir}/cmake/Qt6QuickShapesDesignHelpers/
%{mingw32_libdir}/cmake/Qt6QuickShapesDesignHelpersPrivate
%{mingw32_libdir}/cmake/Qt6QuickTemplates2/
%{mingw32_libdir}/cmake/Qt6QuickTest/
%{mingw32_libdir}/cmake/Qt6QuickTestUtilsPrivate/
%{mingw32_libdir}/cmake/Qt6QuickVectorImage/
%{mingw32_libdir}/cmake/Qt6QuickVectorImageHelpersPrivate/
%{mingw32_libdir}/cmake/Qt6QuickVectorImageHelpers/
%{mingw32_libdir}/cmake/Qt6QuickVectorImageGeneratorPrivate/
%{mingw32_libdir}/cmake/Qt6QuickVectorImagePrivate/
%{mingw32_libdir}/cmake/Qt6QuickWidgets/
%{mingw32_libdir}/cmake/Qt6LabsAnimationPrivate/
%{mingw32_libdir}/cmake/Qt6LabsFolderListModelPrivate/
%{mingw32_libdir}/cmake/Qt6LabsPlatformPrivate/
%{mingw32_libdir}/cmake/Qt6LabsQmlModelsPrivate/
%{mingw32_libdir}/cmake/Qt6LabsSettingsPrivate/
%{mingw32_libdir}/cmake/Qt6LabsSharedImagePrivate/
%{mingw32_libdir}/cmake/Qt6LabsStyleKitImplPrivate/
%{mingw32_libdir}/cmake/Qt6LabsStyleKitPrivate/
%{mingw32_libdir}/cmake/Qt6LabsWavefrontMeshPrivate/
%{mingw32_libdir}/cmake/Qt6QmlCompilerPrivate/
%{mingw32_libdir}/cmake/Qt6QmlCorePrivate/
%{mingw32_libdir}/cmake/Qt6QmlFormatPrivate/
%{mingw32_libdir}/cmake/Qt6QmlLocalStoragePrivate/
%{mingw32_libdir}/cmake/Qt6QmlMetaPrivate/
%{mingw32_libdir}/cmake/Qt6QmlModelsPrivate/
%{mingw32_libdir}/cmake/Qt6QmlNetworkPrivate/
%{mingw32_libdir}/cmake/Qt6QmlPrivate/
%{mingw32_libdir}/cmake/Qt6QmlWorkerScriptPrivate/
%{mingw32_libdir}/cmake/Qt6QmlXmlListModelPrivate/
%{mingw32_libdir}/cmake/Qt6QmltcPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2BasicPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2BasicStyleImplPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2FluentWinUI3StyleImplPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2FusionPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2FusionStyleImplPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2ImaginePrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2ImplPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2MaterialPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2MaterialStyleImplPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2Private/
%{mingw32_libdir}/cmake/Qt6QuickControls2UniversalPrivate/
%{mingw32_libdir}/cmake/Qt6QuickControls2UniversalStyleImplPrivate/
%{mingw32_libdir}/cmake/Qt6QuickDialogs2Private/
%{mingw32_libdir}/cmake/Qt6QuickDialogs2QuickImplPrivate/
%{mingw32_libdir}/cmake/Qt6QuickDialogs2UtilsPrivate/
%{mingw32_libdir}/cmake/Qt6QuickEffects/
%{mingw32_libdir}/cmake/Qt6QuickLayoutsPrivate/
%{mingw32_libdir}/cmake/Qt6QuickNativeStylePrivate/
%{mingw32_libdir}/cmake/Qt6QuickPrivate/
%{mingw32_libdir}/cmake/Qt6QuickTemplates2Private/
%{mingw32_libdir}/cmake/Qt6QuickTestPrivate/
%{mingw32_libdir}/cmake/Qt6QuickWidgetsPrivate/
%{mingw32_libdir}/libQt6LabsAnimation.dll.a
%{mingw32_libdir}/libQt6LabsFolderListModel.dll.a
%{mingw32_libdir}/libQt6LabsPlatform.dll.a
%{mingw32_libdir}/libQt6LabsQmlModels.dll.a
%{mingw32_libdir}/libQt6LabsSettings.dll.a
%{mingw32_libdir}/libQt6LabsSharedImage.dll.a
%{mingw32_libdir}/libQt6LabsStyleKit.dll.a
%{mingw32_libdir}/libQt6LabsStyleKitImpl.dll.a
%{mingw32_libdir}/libQt6LabsSynchronizer.dll.a
%{mingw32_libdir}/libQt6LabsWavefrontMesh.dll.a
%{mingw32_libdir}/libQt6PacketProtocol.a
%{mingw32_libdir}/libQt6Qml.dll.a
%{mingw32_libdir}/libQt6QmlCompiler.dll.a
%{mingw32_libdir}/libQt6QmlCore.dll.a
%{mingw32_libdir}/libQt6QmlDebug.a
%{mingw32_libdir}/libQt6QmlDesignSupport.dll.a
%{mingw32_libdir}/libQt6QmlDom.a
%{mingw32_libdir}/libQt6QmlFormat.a
%{mingw32_libdir}/libQt6QmlLint.a
%{mingw32_libdir}/libQt6QmlLocalStorage.dll.a
%{mingw32_libdir}/libQt6QmlMeta.dll.a
%{mingw32_libdir}/libQt6QmlModels.dll.a
%{mingw32_libdir}/libQt6QmlNetwork.dll.a
%{mingw32_libdir}/libQt6QmlPreview.a
%{mingw32_libdir}/libQt6QmlToolingSettings.a
%{mingw32_libdir}/libQt6QmlTypeRegistrar.a
%{mingw32_libdir}/libQt6QmlWorkerScript.dll.a
%{mingw32_libdir}/libQt6QmlXmlListModel.dll.a
%{mingw32_libdir}/libQt6Qmltc.a
%{mingw32_libdir}/libQt6Quick.dll.a
%{mingw32_libdir}/libQt6QuickControls2.dll.a
%{mingw32_libdir}/libQt6QuickControls2Basic.dll.a
%{mingw32_libdir}/libQt6QuickControls2BasicStyleImpl.dll.a
%{mingw32_libdir}/libQt6QuickControls2FluentWinUI3.dll.a
%{mingw32_libdir}/libQt6QuickControls2FluentWinUI3StyleImpl.dll.a
%{mingw32_libdir}/libQt6QuickControls2Fusion.dll.a
%{mingw32_libdir}/libQt6QuickControls2FusionStyleImpl.dll.a
%{mingw32_libdir}/libQt6QuickControls2Imagine.dll.a
%{mingw32_libdir}/libQt6QuickControls2ImagineStyleImpl.dll.a
%{mingw32_libdir}/libQt6QuickControls2Impl.dll.a
%{mingw32_libdir}/libQt6QuickControls2Material.dll.a
%{mingw32_libdir}/libQt6QuickControls2MaterialStyleImpl.dll.a
%{mingw32_libdir}/libQt6QuickControls2Native.dll.a
%{mingw32_libdir}/libQt6QuickControls2Universal.dll.a
%{mingw32_libdir}/libQt6QuickControls2UniversalStyleImpl.dll.a
%{mingw32_libdir}/libQt6QuickControls2Windows.dll.a
%{mingw32_libdir}/libQt6QuickControls2WindowsStyleImpl.dll.a
%{mingw32_libdir}/libQt6QuickControlsTestUtils.a
%{mingw32_libdir}/libQt6QuickDialogs2.dll.a
%{mingw32_libdir}/libQt6QuickDialogs2QuickImpl.dll.a
%{mingw32_libdir}/libQt6QuickDialogs2Utils.dll.a
%{mingw32_libdir}/libQt6QuickEffects.dll.a
%{mingw32_libdir}/libQt6QuickLayouts.dll.a
%{mingw32_libdir}/libQt6QuickNativeStyle.dll.a
%{mingw32_libdir}/libQt6QuickParticles.dll.a
%{mingw32_libdir}/libQt6QuickShapes.dll.a
%{mingw32_libdir}/libQt6QuickShapesDesignHelpers.dll.a
%{mingw32_libdir}/libQt6QuickTemplates2.dll.a
%{mingw32_libdir}/libQt6QuickTest.dll.a
%{mingw32_libdir}/libQt6QuickTestUtils.a
%{mingw32_libdir}/libQt6QuickVectorImage.dll.a
%{mingw32_libdir}/libQt6QuickVectorImageGenerator.dll.a
%{mingw32_libdir}/libQt6QuickVectorImageHelpers.dll.a
%{mingw32_libdir}/libQt6QuickWidgets.dll.a
%{mingw32_libdir}/pkgconfig/Qt6LabsAnimation.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsFolderListModel.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsPlatform.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsQmlModels.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsSettings.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsSharedImage.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsStyleKit.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsStyleKitImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsSynchronizer.pc
%{mingw32_libdir}/pkgconfig/Qt6LabsWavefrontMesh.pc
%{mingw32_libdir}/pkgconfig/Qt6Qml.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlCompiler.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlCore.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlDesignSupport.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlIntegration.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlLocalStorage.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlMeta.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlModels.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlNetwork.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlWorkerScript.pc
%{mingw32_libdir}/pkgconfig/Qt6QmlXmlListModel.pc
%{mingw32_libdir}/pkgconfig/Qt6Quick.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2Basic.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2BasicStyleImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2FluentWinUI3.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2FluentWinUI3StyleImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2Fusion.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2FusionStyleImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2Imagine.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2ImagineStyleImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2Impl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2Material.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2MaterialStyleImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2Native.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2Universal.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2UniversalStyleImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2Windows.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickControls2WindowsStyleImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickDialogs2.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickDialogs2QuickImpl.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickDialogs2Utils.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickEffects.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickLayouts.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickNativeStyle.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickParticles.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickShapes.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickShapesDesignHelpers.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickTemplates2.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickTest.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickVectorImage.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickVectorImageHelpers.pc
%{mingw32_libdir}/pkgconfig/Qt6QuickWidgets.pc
%{mingw32_libdir}/qt6/metatypes/qt6labsanimation_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labsfolderlistmodel_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labsplatform_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labsqmlmodels_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labssettings_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labssharedimage_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labsstylekit_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labsstylekitimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labssynchronizer_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6labswavefrontmesh_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6packetprotocolprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qml_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlcompiler_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlcore_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmldebugprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmldesignsupport_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmldomprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlformatprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmllintprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmllocalstorage_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlmeta_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlmodels_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlnetwork_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlpreviewprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmltoolingsettingsprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmltyperegistrarprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmltcprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlworkerscript_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6qmlxmllistmodel_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quick_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2basic_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2basicstyleimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2fluentwinui3_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2fluentwinui3styleimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2fusion_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2fusionstyleimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2imagine_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2imaginestyleimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2impl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2material_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2materialstyleimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2native_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2universal_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2universalstyleimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2windows_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrols2windowsstyleimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickcontrolstestutilsprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickdialogs2_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickdialogs2quickimpl_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickdialogs2utils_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickeffects_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quicklayouts_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quicknativestyle_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickparticles_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickshapes_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickshapesdesignhelpers_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quicktemplates2_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quicktest_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quicktestutilsprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickvectorimagegeneratorprivate_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickvectorimagehelpers_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickvectorimage_metatypes.json
%{mingw32_libdir}/qt6/metatypes/qt6quickwidgets_metatypes.json
%{mingw32_libdir}/qt6/mkspecs/features/qmltypes.prf
%{mingw32_libdir}/qt6/mkspecs/features/qmlcache.prf
%{mingw32_libdir}/qt6/mkspecs/features/qtquickcompiler.prf
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsanimation.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsanimation_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsfolderlistmodel.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsfolderlistmodel_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsplatform.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsplatform_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsqmlmodels.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsqmlmodels_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labssettings.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labssettings_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labssharedimage.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labssharedimage_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsstylekit.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsstylekit_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsstylekitimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labsstylekitimpl_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labssynchronizer.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labssynchronizer_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labswavefrontmesh.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_labswavefrontmesh_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_packetprotocol_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qml.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qml_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlcompiler.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlcompiler_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlcore.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlcore_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmldebug_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmldesignsupport.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmldesignsupport_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmldom_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlformat_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlintegration.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmllint_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmllocalstorage.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmllocalstorage_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlmeta.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlmeta_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlmodels.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlmodels_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlnetwork.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlnetwork_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlpreview_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmltest.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmltest_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmltoolingsettings_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmltyperegistrar_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmltc_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlworkerscript.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlworkerscript_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlxmllistmodel.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_qmlxmllistmodel_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quick.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quick_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2basic.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2basic_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2basicstyleimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2basicstyleimpl_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3styleimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3styleimpl_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fusion.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fusion_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fusionstyleimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fusionstyleimpl_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2imagine.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2imagine_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2imaginestyleimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2impl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2impl_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2material.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2material_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2materialstyleimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2materialstyleimpl_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2native.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2universal.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2universal_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2universalstyleimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2universalstyleimpl_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2windows.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2windowsstyleimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrolstestutilsprivate_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2quickimpl.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2quickimpl_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2utils.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2utils_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickeffects.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickeffects_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quicklayouts.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quicklayouts_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quicknativestyle.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quicknativestyle_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickparticles.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickparticles_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickshapes.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickshapes_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickshapesdesignhelpers.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickshapesdesignhelpers_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quicktemplates2.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quicktemplates2_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quicktestutilsprivate_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimagegenerator_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimagehelpers.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimagehelpers_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimage.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimage_private.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickwidgets.pri
%{mingw32_libdir}/qt6/mkspecs/modules/qt_lib_quickwidgets_private.pri
%{mingw32_libdir}/qt6/modules/LabsAnimation.json
%{mingw32_libdir}/qt6/modules/LabsFolderListModel.json
%{mingw32_libdir}/qt6/modules/LabsQmlModels.json
%{mingw32_libdir}/qt6/modules/LabsPlatform.json
%{mingw32_libdir}/qt6/modules/LabsSettings.json
%{mingw32_libdir}/qt6/modules/LabsSharedImage.json
%{mingw32_libdir}/qt6/modules/LabsStyleKit.json
%{mingw32_libdir}/qt6/modules/LabsStyleKitImpl.json
%{mingw32_libdir}/qt6/modules/LabsSynchronizer.json
%{mingw32_libdir}/qt6/modules/LabsWavefrontMesh.json
%{mingw32_libdir}/qt6/modules/PacketProtocolPrivate.json
%{mingw32_libdir}/qt6/modules/Qml.json
%{mingw32_libdir}/qt6/modules/QmlCompiler.json
%{mingw32_libdir}/qt6/modules/QmlCore.json
%{mingw32_libdir}/qt6/modules/QmlDebugPrivate.json
%{mingw32_libdir}/qt6/modules/QmlDesignSupport.json
%{mingw32_libdir}/qt6/modules/QmlDomPrivate.json
%{mingw32_libdir}/qt6/modules/QmlFormatPrivate.json
%{mingw32_libdir}/qt6/modules/QmlIntegration.json
%{mingw32_libdir}/qt6/modules/QmlLintPrivate.json
%{mingw32_libdir}/qt6/modules/QmlLocalStorage.json
%{mingw32_libdir}/qt6/modules/QmlMeta.json
%{mingw32_libdir}/qt6/modules/QmlModels.json
%{mingw32_libdir}/qt6/modules/QmlNetwork.json
%{mingw32_libdir}/qt6/modules/QmlPreviewPrivate.json
%{mingw32_libdir}/qt6/modules/QmlToolingSettingsPrivate.json
%{mingw32_libdir}/qt6/modules/QmlTypeRegistrarPrivate.json
%{mingw32_libdir}/qt6/modules/QmltcPrivate.json
%{mingw32_libdir}/qt6/modules/QmlWorkerScript.json
%{mingw32_libdir}/qt6/modules/QmlXmlListModel.json
%{mingw32_libdir}/qt6/modules/Quick.json
%{mingw32_libdir}/qt6/modules/QuickControls2.json
%{mingw32_libdir}/qt6/modules/QuickControls2Basic.json
%{mingw32_libdir}/qt6/modules/QuickControls2BasicStyleImpl.json
%{mingw32_libdir}/qt6/modules/QuickControls2FluentWinUI3.json
%{mingw32_libdir}/qt6/modules/QuickControls2FluentWinUI3StyleImpl.json
%{mingw32_libdir}/qt6/modules/QuickControls2Fusion.json
%{mingw32_libdir}/qt6/modules/QuickControls2FusionStyleImpl.json
%{mingw32_libdir}/qt6/modules/QuickControls2Imagine.json
%{mingw32_libdir}/qt6/modules/QuickControls2ImagineStyleImpl.json
%{mingw32_libdir}/qt6/modules/QuickControls2Impl.json
%{mingw32_libdir}/qt6/modules/QuickControls2Material.json
%{mingw32_libdir}/qt6/modules/QuickControls2MaterialStyleImpl.json
%{mingw32_libdir}/qt6/modules/QuickControls2Native.json
%{mingw32_libdir}/qt6/modules/QuickControls2Universal.json
%{mingw32_libdir}/qt6/modules/QuickControls2UniversalStyleImpl.json
%{mingw32_libdir}/qt6/modules/QuickControls2Windows.json
%{mingw32_libdir}/qt6/modules/QuickControls2WindowsStyleImpl.json
%{mingw32_libdir}/qt6/modules/QuickControlsTestUtilsPrivate.json
%{mingw32_libdir}/qt6/modules/QuickDialogs2.json
%{mingw32_libdir}/qt6/modules/QuickDialogs2QuickImpl.json
%{mingw32_libdir}/qt6/modules/QuickDialogs2Utils.json
%{mingw32_libdir}/qt6/modules/QuickEffects.json
%{mingw32_libdir}/qt6/modules/QuickLayouts.json
%{mingw32_libdir}/qt6/modules/QuickNativeStyle.json
%{mingw32_libdir}/qt6/modules/QuickParticles.json
%{mingw32_libdir}/qt6/modules/QuickShapes.json
%{mingw32_libdir}/qt6/modules/QuickShapesDesignHelpers.json
%{mingw32_libdir}/qt6/modules/QuickTemplates2.json
%{mingw32_libdir}/qt6/modules/QuickTest.json
%{mingw32_libdir}/qt6/modules/QuickTestUtilsPrivate.json
%{mingw32_libdir}/qt6/modules/QuickVectorImageGeneratorPrivate.json
%{mingw32_libdir}/qt6/modules/QuickVectorImageHelpers.json
%{mingw32_libdir}/qt6/modules/QuickVectorImage.json
%{mingw32_libdir}/qt6/modules/QuickWidgets.json
%{mingw32_libdir}/qt6/plugins/qmltooling/
%{mingw32_libdir}/qt6/qml/
%{mingw32_libdir}/qt6/sbom/%{qt_module}-%{qt_version}.spdx


# Win64
%files -n mingw64-qt6-%{qt_module}
%license LICENSES/*GPL*
%{mingw64_bindir}/Qt6LabsAnimation.dll
%{mingw64_bindir}/Qt6LabsFolderListModel.dll
%{mingw64_bindir}/Qt6LabsQmlModels.dll
%{mingw64_bindir}/Qt6LabsPlatform.dll
%{mingw64_bindir}/Qt6LabsSettings.dll
%{mingw64_bindir}/Qt6LabsSharedImage.dll
%{mingw64_bindir}/Qt6LabsStyleKit.dll
%{mingw64_bindir}/Qt6LabsStyleKitImpl.dll
%{mingw64_bindir}/Qt6LabsSynchronizer.dll
%{mingw64_bindir}/Qt6LabsWavefrontMesh.dll
%{mingw64_bindir}/Qt6Qml.dll
%{mingw64_bindir}/Qt6QmlCompiler.dll
%{mingw64_bindir}/Qt6QmlCore.dll
%{mingw64_bindir}/Qt6QmlDesignSupport.dll
%{mingw64_bindir}/Qt6QmlLocalStorage.dll
%{mingw64_bindir}/Qt6QmlMeta.dll
%{mingw64_bindir}/Qt6QmlModels.dll
%{mingw64_bindir}/Qt6QmlNetwork.dll
%{mingw64_bindir}/Qt6QmlWorkerScript.dll
%{mingw64_bindir}/Qt6QmlXmlListModel.dll
%{mingw64_bindir}/Qt6Quick.dll
%{mingw64_bindir}/Qt6QuickControls2.dll
%{mingw64_bindir}/Qt6QuickControls2Basic.dll
%{mingw64_bindir}/Qt6QuickControls2BasicStyleImpl.dll
%{mingw64_bindir}/Qt6QuickControls2FluentWinUI3.dll
%{mingw64_bindir}/Qt6QuickControls2FluentWinUI3StyleImpl.dll
%{mingw64_bindir}/Qt6QuickControls2Fusion.dll
%{mingw64_bindir}/Qt6QuickControls2FusionStyleImpl.dll
%{mingw64_bindir}/Qt6QuickControls2Imagine.dll
%{mingw64_bindir}/Qt6QuickControls2ImagineStyleImpl.dll
%{mingw64_bindir}/Qt6QuickControls2Impl.dll
%{mingw64_bindir}/Qt6QuickControls2Material.dll
%{mingw64_bindir}/Qt6QuickControls2MaterialStyleImpl.dll
%{mingw64_bindir}/Qt6QuickControls2Native.dll
%{mingw64_bindir}/Qt6QuickControls2Universal.dll
%{mingw64_bindir}/Qt6QuickControls2UniversalStyleImpl.dll
%{mingw64_bindir}/Qt6QuickControls2Windows.dll
%{mingw64_bindir}/Qt6QuickControls2WindowsStyleImpl.dll
%{mingw64_bindir}/Qt6QuickDialogs2.dll
%{mingw64_bindir}/Qt6QuickDialogs2QuickImpl.dll
%{mingw64_bindir}/Qt6QuickDialogs2Utils.dll
%{mingw64_bindir}/Qt6QuickEffects.dll
%{mingw64_bindir}/Qt6QuickLayouts.dll
%{mingw64_bindir}/Qt6QuickNativeStyle.dll
%{mingw64_bindir}/Qt6QuickParticles.dll
%{mingw64_bindir}/Qt6QuickShapes.dll
%{mingw64_bindir}/Qt6QuickShapesDesignHelpers.dll
%{mingw64_bindir}/Qt6QuickTemplates2.dll
%{mingw64_bindir}/Qt6QuickTest.dll
%{mingw64_bindir}/Qt6QuickVectorImageGenerator.dll
%{mingw64_bindir}/Qt6QuickVectorImageHelpers.dll
%{mingw64_bindir}/Qt6QuickVectorImage.dll
%{mingw64_bindir}/Qt6QuickWidgets.dll


%{mingw64_bindir}/qml-qt6.exe
%{mingw64_bindir}/qmleasing-qt6.exe
%{mingw64_bindir}/qmlpreview-qt6.exe
%{mingw64_bindir}/qmlscene-qt6.exe
%{mingw64_bindir}/qmltestrunner-qt6.exe
%{mingw64_includedir}/qt6/QtLabsAnimation/
%{mingw64_includedir}/qt6/QtLabsFolderListModel/
%{mingw64_includedir}/qt6/QtLabsQmlModels/
%{mingw64_includedir}/qt6/QtLabsPlatform/
%{mingw64_includedir}/qt6/QtLabsSettings/
%{mingw64_includedir}/qt6/QtLabsSharedImage/
%{mingw64_includedir}/qt6/QtLabsStyleKit/
%{mingw64_includedir}/qt6/QtLabsStyleKitImpl/
%{mingw64_includedir}/qt6/QtLabsSynchronizer/
%{mingw64_includedir}/qt6/QtLabsWavefrontMesh/
%{mingw64_includedir}/qt6/QtPacketProtocol/
%{mingw64_includedir}/qt6/QtQml/
%{mingw64_includedir}/qt6/QtQmlCompiler/
%{mingw64_includedir}/qt6/QtQmlCore/
%{mingw64_includedir}/qt6/QtQmlDebug/
%{mingw64_includedir}/qt6/QtQmlDesignSupport/
%{mingw64_includedir}/qt6/QtQmlDom/
%{mingw64_includedir}/qt6/QtQmlFormat/
%{mingw64_includedir}/qt6/QtQmlIntegration/
%{mingw64_includedir}/qt6/QtQmlLint/
%{mingw64_includedir}/qt6/QtQmlLocalStorage/
%{mingw64_includedir}/qt6/QtQmlMeta/
%{mingw64_includedir}/qt6/QtQmlModels/
%{mingw64_includedir}/qt6/QtQmlNetwork/
%{mingw64_includedir}/qt6/QtQmlPreview/
%{mingw64_includedir}/qt6/QtQmlToolingSettings/
%{mingw64_includedir}/qt6/QtQmlTypeRegistrar/
%{mingw64_includedir}/qt6/QtQmlWorkerScript/
%{mingw64_includedir}/qt6/QtQmlXmlListModel/
%{mingw64_includedir}/qt6/QtQmltc/
%{mingw64_includedir}/qt6/QtQuick/
%{mingw64_includedir}/qt6/QtQuickControls2/
%{mingw64_includedir}/qt6/QtQuickControls2Basic/
%{mingw64_includedir}/qt6/QtQuickControls2BasicStyleImpl/
%{mingw64_includedir}/qt6/QtQuickControls2FluentWinUI3/
%{mingw64_includedir}/qt6/QtQuickControls2FluentWinUI3StyleImpl/
%{mingw64_includedir}/qt6/QtQuickControls2Fusion/
%{mingw64_includedir}/qt6/QtQuickControls2FusionStyleImpl/
%{mingw64_includedir}/qt6/QtQuickControls2Imagine/
%{mingw64_includedir}/qt6/QtQuickControls2ImagineStyleImpl
%{mingw64_includedir}/qt6/QtQuickControls2Impl/
%{mingw64_includedir}/qt6/QtQuickControls2Material/
%{mingw64_includedir}/qt6/QtQuickControls2MaterialStyleImpl/
%{mingw64_includedir}/qt6/QtQuickControls2Native/
%{mingw64_includedir}/qt6/QtQuickControls2Universal/
%{mingw64_includedir}/qt6/QtQuickControls2UniversalStyleImpl/
%{mingw64_includedir}/qt6/QtQuickControls2Windows/
%{mingw64_includedir}/qt6/QtQuickControls2WindowsStyleImpl/
%{mingw64_includedir}/qt6/QtQuickControlsTestUtils/
%{mingw64_includedir}/qt6/QtQuickDialogs2/
%{mingw64_includedir}/qt6/QtQuickDialogs2QuickImpl/
%{mingw64_includedir}/qt6/QtQuickDialogs2Utils/
%{mingw64_includedir}/qt6/QtQuickEffects/
%{mingw64_includedir}/qt6/QtQuickLayouts/
%{mingw64_includedir}/qt6/QtQuickNativeStyle/
%{mingw64_includedir}/qt6/QtQuickParticles/
%{mingw64_includedir}/qt6/QtQuickShapes/
%{mingw64_includedir}/qt6/QtQuickShapesDesignHelpers/
%{mingw64_includedir}/qt6/QtQuickTemplates2/
%{mingw64_includedir}/qt6/QtQuickTest/
%{mingw64_includedir}/qt6/QtQuickTestUtils/
%{mingw64_includedir}/qt6/QtQuickVectorImage/
%{mingw64_includedir}/qt6/QtQuickVectorImageGenerator/
%{mingw64_includedir}/qt6/QtQuickVectorImageHelpers/
%{mingw64_includedir}/qt6/QtQuickWidgets/
%{mingw64_libdir}/Qt6LabsAnimation.prl
%{mingw64_libdir}/Qt6LabsFolderListModel.prl
%{mingw64_libdir}/Qt6LabsQmlModels.prl
%{mingw64_libdir}/Qt6LabsPlatform.prl
%{mingw64_libdir}/Qt6LabsSettings.prl
%{mingw64_libdir}/Qt6LabsSharedImage.prl
%{mingw64_libdir}/Qt6LabsStyleKit.prl
%{mingw64_libdir}/Qt6LabsStyleKitImpl.prl
%{mingw64_libdir}/Qt6LabsSynchronizer.prl
%{mingw64_libdir}/Qt6LabsWavefrontMesh.prl
%{mingw64_libdir}/Qt6PacketProtocol.prl
%{mingw64_libdir}/Qt6Qml.prl
%{mingw64_libdir}/Qt6QmlCompiler.prl
%{mingw64_libdir}/Qt6QmlCore.prl
%{mingw64_libdir}/Qt6QmlDebug.prl
%{mingw64_libdir}/Qt6QmlDesignSupport.prl
%{mingw64_libdir}/Qt6QmlDom.prl
%{mingw64_libdir}/Qt6QmlFormat.prl
%{mingw64_libdir}/Qt6QmlLint.prl
%{mingw64_libdir}/Qt6QmlLocalStorage.prl
%{mingw64_libdir}/Qt6QmlMeta.prl
%{mingw64_libdir}/Qt6QmlModels.prl
%{mingw64_libdir}/Qt6QmlNetwork.prl
%{mingw64_libdir}/Qt6QmlPreview.prl
%{mingw64_libdir}/Qt6QmlToolingSettings.prl
%{mingw64_libdir}/Qt6QmlTypeRegistrar.prl
%{mingw64_libdir}/Qt6QmlWorkerScript.prl
%{mingw64_libdir}/Qt6QmlXmlListModel.prl
%{mingw64_libdir}/Qt6Qmltc.prl
%{mingw64_libdir}/Qt6Quick.prl
%{mingw64_libdir}/Qt6QuickControls2.prl
%{mingw64_libdir}/Qt6QuickControls2Basic.prl
%{mingw64_libdir}/Qt6QuickControls2BasicStyleImpl.prl
%{mingw64_libdir}/Qt6QuickControls2FluentWinUI3.prl
%{mingw64_libdir}/Qt6QuickControls2FluentWinUI3StyleImpl.prl
%{mingw64_libdir}/Qt6QuickControls2Fusion.prl
%{mingw64_libdir}/Qt6QuickControls2FusionStyleImpl.prl
%{mingw64_libdir}/Qt6QuickControls2Imagine.prl
%{mingw64_libdir}/Qt6QuickControls2ImagineStyleImpl.prl
%{mingw64_libdir}/Qt6QuickControls2Impl.prl
%{mingw64_libdir}/Qt6QuickControls2Material.prl
%{mingw64_libdir}/Qt6QuickControls2MaterialStyleImpl.prl
%{mingw64_libdir}/Qt6QuickControls2Native.prl
%{mingw64_libdir}/Qt6QuickControls2Universal.prl
%{mingw64_libdir}/Qt6QuickControls2UniversalStyleImpl.prl
%{mingw64_libdir}/Qt6QuickControls2Windows.prl
%{mingw64_libdir}/Qt6QuickControls2WindowsStyleImpl.prl
%{mingw64_libdir}/Qt6QuickControlsTestUtils.prl
%{mingw64_libdir}/Qt6QuickDialogs2.prl
%{mingw64_libdir}/Qt6QuickDialogs2QuickImpl.prl
%{mingw64_libdir}/Qt6QuickDialogs2Utils.prl
%{mingw64_libdir}/Qt6QuickEffects.prl
%{mingw64_libdir}/Qt6QuickLayouts.prl
%{mingw64_libdir}/Qt6QuickNativeStyle.prl
%{mingw64_libdir}/Qt6QuickParticles.prl
%{mingw64_libdir}/Qt6QuickShapes.prl
%{mingw64_libdir}/Qt6QuickShapesDesignHelpers.prl
%{mingw64_libdir}/Qt6QuickTemplates2.prl
%{mingw64_libdir}/Qt6QuickTest.prl
%{mingw64_libdir}/Qt6QuickTestUtils.prl
%{mingw64_libdir}/Qt6QuickVectorImageGenerator.prl
%{mingw64_libdir}/Qt6QuickVectorImageHelpers.prl
%{mingw64_libdir}/Qt6QuickVectorImage.prl
%{mingw64_libdir}/Qt6QuickWidgets.prl
%{mingw64_libdir}/cmake/Qt6BuildInternals/
%{mingw64_libdir}/cmake/Qt6LabsAnimation/
%{mingw64_libdir}/cmake/Qt6LabsFolderListModel/
%{mingw64_libdir}/cmake/Qt6LabsQmlModels/
%{mingw64_libdir}/cmake/Qt6LabsPlatform/
%{mingw64_libdir}/cmake/Qt6LabsSettings/
%{mingw64_libdir}/cmake/Qt6LabsSharedImage/
%{mingw64_libdir}/cmake/Qt6LabsStyleKit/
%{mingw64_libdir}/cmake/Qt6LabsStyleKitImpl/
%{mingw64_libdir}/cmake/Qt6LabsSynchronizer/
%{mingw64_libdir}/cmake/Qt6LabsSynchronizerPrivate/
%{mingw64_libdir}/cmake/Qt6LabsWavefrontMesh/
%{mingw64_libdir}/cmake/Qt6PacketProtocolPrivate/
%{mingw64_libdir}/cmake/Qt6Qml/
%{mingw64_libdir}/cmake/Qt6QmlCompiler/
%{mingw64_libdir}/cmake/Qt6QmlCore/
%{mingw64_libdir}/cmake/Qt6QmlDebugPrivate/
%{mingw64_libdir}/cmake/Qt6QmlDesignSupport/
%{mingw64_libdir}/cmake/Qt6QmlDesignSupportPrivate/
%{mingw64_libdir}/cmake/Qt6QmlDomPrivate/
%{mingw64_libdir}/cmake/Qt6QmlIntegration/
%{mingw64_libdir}/cmake/Qt6QmlLintPrivate/
%{mingw64_libdir}/cmake/Qt6QmlLocalStorage/
%{mingw64_libdir}/cmake/Qt6QmlMeta/
%{mingw64_libdir}/cmake/Qt6QmlModels/
%{mingw64_libdir}/cmake/Qt6QmlNetwork/
%{mingw64_libdir}/cmake/Qt6QmlPreviewPrivate/
%{mingw64_libdir}/cmake/Qt6QmlToolingSettingsPrivate/
%{mingw64_libdir}/cmake/Qt6QmlTypeRegistrarPrivate/
%{mingw64_libdir}/cmake/Qt6QmlWorkerScript/
%{mingw64_libdir}/cmake/Qt6QmlXmlListModel/
%{mingw64_libdir}/cmake/Qt6Quick/
%{mingw64_libdir}/cmake/Qt6QuickControls2/
%{mingw64_libdir}/cmake/Qt6QuickControls2Basic/
%{mingw64_libdir}/cmake/Qt6QuickControls2BasicStyleImpl/
%{mingw64_libdir}/cmake/Qt6QuickControls2FluentWinUI3/
%{mingw64_libdir}/cmake/Qt6QuickControls2FluentWinUI3Private/
%{mingw64_libdir}/cmake/Qt6QuickControls2FluentWinUI3StyleImpl/
%{mingw64_libdir}/cmake/Qt6QuickControls2Fusion/
%{mingw64_libdir}/cmake/Qt6QuickControls2FusionStyleImpl/
%{mingw64_libdir}/cmake/Qt6QuickControls2Imagine/
%{mingw64_libdir}/cmake/Qt6QuickControls2ImagineStyleImpl/
%{mingw64_libdir}/cmake/Qt6QuickControls2Impl/
%{mingw64_libdir}/cmake/Qt6QuickControls2Material/
%{mingw64_libdir}/cmake/Qt6QuickControls2MaterialStyleImpl/
%{mingw64_libdir}/cmake/Qt6QuickControls2Native/
%{mingw64_libdir}/cmake/Qt6QuickControls2Universal/
%{mingw64_libdir}/cmake/Qt6QuickControls2UniversalStyleImpl/
%{mingw64_libdir}/cmake/Qt6QuickControls2Windows/
%{mingw64_libdir}/cmake/Qt6QuickControls2WindowsStyleImpl/
%{mingw64_libdir}/cmake/Qt6QuickControlsTestUtilsPrivate/
%{mingw64_libdir}/cmake/Qt6QuickDialogs2/
%{mingw64_libdir}/cmake/Qt6QuickDialogs2QuickImpl/
%{mingw64_libdir}/cmake/Qt6QuickDialogs2Utils/
%{mingw64_libdir}/cmake/Qt6QuickEffectsPrivate/
%{mingw64_libdir}/cmake/Qt6QuickLayouts/
%{mingw64_libdir}/cmake/Qt6QuickNativeStyle/
%{mingw64_libdir}/cmake/Qt6QuickParticles/
%{mingw64_libdir}/cmake/Qt6QuickParticlesPrivate/
%{mingw64_libdir}/cmake/Qt6QuickShapes/
%{mingw64_libdir}/cmake/Qt6QuickShapesPrivate/
%{mingw64_libdir}/cmake/Qt6QuickShapesDesignHelpers/
%{mingw64_libdir}/cmake/Qt6QuickShapesDesignHelpersPrivate
%{mingw64_libdir}/cmake/Qt6QuickTemplates2/
%{mingw64_libdir}/cmake/Qt6QuickTest/
%{mingw64_libdir}/cmake/Qt6QuickTestUtilsPrivate/
%{mingw64_libdir}/cmake/Qt6QuickVectorImagePrivate/
%{mingw64_libdir}/cmake/Qt6QuickVectorImage/
%{mingw64_libdir}/cmake/Qt6QuickVectorImageHelpersPrivate/
%{mingw64_libdir}/cmake/Qt6QuickVectorImageHelpers/
%{mingw64_libdir}/cmake/Qt6QuickVectorImageGeneratorPrivate/
%{mingw64_libdir}/cmake/Qt6QuickWidgets/
%{mingw64_libdir}/cmake/Qt6LabsAnimationPrivate/
%{mingw64_libdir}/cmake/Qt6LabsFolderListModelPrivate/
%{mingw64_libdir}/cmake/Qt6LabsPlatformPrivate/
%{mingw64_libdir}/cmake/Qt6LabsQmlModelsPrivate/
%{mingw64_libdir}/cmake/Qt6LabsSettingsPrivate/
%{mingw64_libdir}/cmake/Qt6LabsSharedImagePrivate/
%{mingw64_libdir}/cmake/Qt6LabsStyleKitImplPrivate/
%{mingw64_libdir}/cmake/Qt6LabsStyleKitPrivate/
%{mingw64_libdir}/cmake/Qt6LabsWavefrontMeshPrivate/
%{mingw64_libdir}/cmake/Qt6QmlCompilerPrivate/
%{mingw64_libdir}/cmake/Qt6QmlCorePrivate/
%{mingw64_libdir}/cmake/Qt6QmlFormatPrivate/
%{mingw64_libdir}/cmake/Qt6QmlLocalStoragePrivate/
%{mingw64_libdir}/cmake/Qt6QmlMetaPrivate/
%{mingw64_libdir}/cmake/Qt6QmlModelsPrivate/
%{mingw64_libdir}/cmake/Qt6QmlNetworkPrivate/
%{mingw64_libdir}/cmake/Qt6QmlPrivate/
%{mingw64_libdir}/cmake/Qt6QmlWorkerScriptPrivate/
%{mingw64_libdir}/cmake/Qt6QmlXmlListModelPrivate/
%{mingw64_libdir}/cmake/Qt6QmltcPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2BasicPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2BasicStyleImplPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2FluentWinUI3StyleImplPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2FusionPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2FusionStyleImplPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2ImaginePrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2ImplPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2MaterialPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2MaterialStyleImplPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2Private/
%{mingw64_libdir}/cmake/Qt6QuickControls2UniversalPrivate/
%{mingw64_libdir}/cmake/Qt6QuickControls2UniversalStyleImplPrivate/
%{mingw64_libdir}/cmake/Qt6QuickDialogs2Private/
%{mingw64_libdir}/cmake/Qt6QuickDialogs2QuickImplPrivate/
%{mingw64_libdir}/cmake/Qt6QuickDialogs2UtilsPrivate/
%{mingw64_libdir}/cmake/Qt6QuickEffects/
%{mingw64_libdir}/cmake/Qt6QuickLayoutsPrivate/
%{mingw64_libdir}/cmake/Qt6QuickNativeStylePrivate/
%{mingw64_libdir}/cmake/Qt6QuickPrivate/
%{mingw64_libdir}/cmake/Qt6QuickTemplates2Private/
%{mingw64_libdir}/cmake/Qt6QuickTestPrivate/
%{mingw64_libdir}/cmake/Qt6QuickWidgetsPrivate/
%{mingw64_libdir}/libQt6LabsAnimation.dll.a
%{mingw64_libdir}/libQt6LabsFolderListModel.dll.a
%{mingw64_libdir}/libQt6LabsPlatform.dll.a
%{mingw64_libdir}/libQt6LabsQmlModels.dll.a
%{mingw64_libdir}/libQt6LabsSettings.dll.a
%{mingw64_libdir}/libQt6LabsSharedImage.dll.a
%{mingw64_libdir}/libQt6LabsStyleKit.dll.a
%{mingw64_libdir}/libQt6LabsStyleKitImpl.dll.a
%{mingw64_libdir}/libQt6LabsSynchronizer.dll.a
%{mingw64_libdir}/libQt6LabsWavefrontMesh.dll.a
%{mingw64_libdir}/libQt6PacketProtocol.a
%{mingw64_libdir}/libQt6Qml.dll.a
%{mingw64_libdir}/libQt6QmlCompiler.dll.a
%{mingw64_libdir}/libQt6QmlCore.dll.a
%{mingw64_libdir}/libQt6QmlDebug.a
%{mingw64_libdir}/libQt6QmlDesignSupport.dll.a
%{mingw64_libdir}/libQt6QmlDom.a
%{mingw64_libdir}/libQt6QmlFormat.a
%{mingw64_libdir}/libQt6QmlLint.a
%{mingw64_libdir}/libQt6QmlLocalStorage.dll.a
%{mingw64_libdir}/libQt6QmlMeta.dll.a
%{mingw64_libdir}/libQt6QmlModels.dll.a
%{mingw64_libdir}/libQt6QmlNetwork.dll.a
%{mingw64_libdir}/libQt6QmlPreview.a
%{mingw64_libdir}/libQt6QmlToolingSettings.a
%{mingw64_libdir}/libQt6QmlTypeRegistrar.a
%{mingw64_libdir}/libQt6QmlWorkerScript.dll.a
%{mingw64_libdir}/libQt6QmlXmlListModel.dll.a
%{mingw64_libdir}/libQt6Qmltc.a
%{mingw64_libdir}/libQt6Quick.dll.a
%{mingw64_libdir}/libQt6QuickControls2.dll.a
%{mingw64_libdir}/libQt6QuickControls2Basic.dll.a
%{mingw64_libdir}/libQt6QuickControls2BasicStyleImpl.dll.a
%{mingw64_libdir}/libQt6QuickControls2FluentWinUI3.dll.a
%{mingw64_libdir}/libQt6QuickControls2FluentWinUI3StyleImpl.dll.a
%{mingw64_libdir}/libQt6QuickControls2Fusion.dll.a
%{mingw64_libdir}/libQt6QuickControls2FusionStyleImpl.dll.a
%{mingw64_libdir}/libQt6QuickControls2Imagine.dll.a
%{mingw64_libdir}/libQt6QuickControls2ImagineStyleImpl.dll.a
%{mingw64_libdir}/libQt6QuickControls2Impl.dll.a
%{mingw64_libdir}/libQt6QuickControls2Material.dll.a
%{mingw64_libdir}/libQt6QuickControls2MaterialStyleImpl.dll.a
%{mingw64_libdir}/libQt6QuickControls2Native.dll.a
%{mingw64_libdir}/libQt6QuickControls2Universal.dll.a
%{mingw64_libdir}/libQt6QuickControls2UniversalStyleImpl.dll.a
%{mingw64_libdir}/libQt6QuickControls2Windows.dll.a
%{mingw64_libdir}/libQt6QuickControls2WindowsStyleImpl.dll.a
%{mingw64_libdir}/libQt6QuickControlsTestUtils.a
%{mingw64_libdir}/libQt6QuickDialogs2.dll.a
%{mingw64_libdir}/libQt6QuickDialogs2QuickImpl.dll.a
%{mingw64_libdir}/libQt6QuickDialogs2Utils.dll.a
%{mingw64_libdir}/libQt6QuickEffects.dll.a
%{mingw64_libdir}/libQt6QuickLayouts.dll.a
%{mingw64_libdir}/libQt6QuickNativeStyle.dll.a
%{mingw64_libdir}/libQt6QuickParticles.dll.a
%{mingw64_libdir}/libQt6QuickShapes.dll.a
%{mingw64_libdir}/libQt6QuickShapesDesignHelpers.dll.a
%{mingw64_libdir}/libQt6QuickTemplates2.dll.a
%{mingw64_libdir}/libQt6QuickTest.dll.a
%{mingw64_libdir}/libQt6QuickTestUtils.a
%{mingw64_libdir}/libQt6QuickVectorImageGenerator.dll.a
%{mingw64_libdir}/libQt6QuickVectorImageHelpers.dll.a
%{mingw64_libdir}/libQt6QuickVectorImage.dll.a
%{mingw64_libdir}/libQt6QuickWidgets.dll.a
%{mingw64_libdir}/pkgconfig/Qt6LabsAnimation.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsFolderListModel.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsPlatform.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsQmlModels.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsSettings.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsSharedImage.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsStyleKit.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsStyleKitImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsSynchronizer.pc
%{mingw64_libdir}/pkgconfig/Qt6LabsWavefrontMesh.pc
%{mingw64_libdir}/pkgconfig/Qt6Qml.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlCompiler.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlCore.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlDesignSupport.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlIntegration.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlLocalStorage.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlMeta.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlModels.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlNetwork.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlWorkerScript.pc
%{mingw64_libdir}/pkgconfig/Qt6QmlXmlListModel.pc
%{mingw64_libdir}/pkgconfig/Qt6Quick.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2Basic.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2BasicStyleImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2FluentWinUI3.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2FluentWinUI3StyleImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2Fusion.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2FusionStyleImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2Imagine.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2ImagineStyleImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2Impl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2Material.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2MaterialStyleImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2Native.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2Universal.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2UniversalStyleImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2Windows.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickControls2WindowsStyleImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickDialogs2.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickDialogs2QuickImpl.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickDialogs2Utils.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickEffects.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickLayouts.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickNativeStyle.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickParticles.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickShapes.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickShapesDesignHelpers.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickTemplates2.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickTest.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickVectorImageHelpers.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickVectorImage.pc
%{mingw64_libdir}/pkgconfig/Qt6QuickWidgets.pc
%{mingw64_libdir}/qt6/metatypes/qt6labsanimation_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labsfolderlistmodel_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labsplatform_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labsqmlmodels_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labssettings_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labssharedimage_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labsstylekit_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labsstylekitimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labssynchronizer_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6labswavefrontmesh_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6packetprotocolprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qml_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlcompiler_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlcore_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmldebugprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmldesignsupport_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmldomprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlformatprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmllintprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmllocalstorage_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlmeta_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlmodels_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlnetwork_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlpreviewprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmltoolingsettingsprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmltyperegistrarprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmltcprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlworkerscript_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6qmlxmllistmodel_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quick_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2basic_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2basicstyleimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2fluentwinui3_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2fluentwinui3styleimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2fusion_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2fusionstyleimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2imagine_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2imaginestyleimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2impl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2material_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2materialstyleimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2native_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2universal_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2universalstyleimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2windows_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrols2windowsstyleimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickcontrolstestutilsprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickdialogs2_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickdialogs2quickimpl_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickdialogs2utils_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickeffects_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quicklayouts_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quicknativestyle_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickparticles_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickshapes_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickshapesdesignhelpers_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quicktemplates2_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quicktest_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quicktestutilsprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickvectorimagegeneratorprivate_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickvectorimagehelpers_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickvectorimage_metatypes.json
%{mingw64_libdir}/qt6/metatypes/qt6quickwidgets_metatypes.json
%{mingw64_libdir}/qt6/mkspecs/features/qmltypes.prf
%{mingw64_libdir}/qt6/mkspecs/features/qmlcache.prf
%{mingw64_libdir}/qt6/mkspecs/features/qtquickcompiler.prf
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsanimation.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsanimation_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsfolderlistmodel.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsfolderlistmodel_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsplatform.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsplatform_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsqmlmodels.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsqmlmodels_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labssettings.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labssettings_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labssharedimage.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labssharedimage_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsstylekit.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsstylekit_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsstylekitimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labsstylekitimpl_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labssynchronizer.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labssynchronizer_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labswavefrontmesh.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_labswavefrontmesh_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_packetprotocol_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qml.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qml_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlcompiler.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlcompiler_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlcore.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlcore_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmldebug_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmldesignsupport.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmldesignsupport_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmldom_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlformat_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlintegration.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmllint_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmllocalstorage.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmllocalstorage_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlmeta.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlmeta_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlmodels.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlmodels_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlnetwork.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlnetwork_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlpreview_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmltest.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmltest_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmltoolingsettings_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmltyperegistrar_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmltc_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlworkerscript.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlworkerscript_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlxmllistmodel.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_qmlxmllistmodel_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quick.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quick_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2basic.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2basic_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2basicstyleimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2basicstyleimpl_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3styleimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fluentwinui3styleimpl_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fusion.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fusion_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fusionstyleimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2fusionstyleimpl_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2imagine.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2imagine_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2imaginestyleimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2impl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2impl_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2material.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2material_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2materialstyleimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2materialstyleimpl_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2native.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2universal.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2universal_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2universalstyleimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2universalstyleimpl_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2windows.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrols2windowsstyleimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickcontrolstestutilsprivate_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2quickimpl.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2quickimpl_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2utils.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickdialogs2utils_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickeffects.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickeffects_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quicklayouts.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quicklayouts_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quicknativestyle.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quicknativestyle_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickparticles.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickparticles_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickshapes.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickshapes_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickshapesdesignhelpers.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickshapesdesignhelpers_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quicktemplates2.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quicktemplates2_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quicktestutilsprivate_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimagegenerator_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimagehelpers.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimagehelpers_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimage.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickvectorimage_private.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickwidgets.pri
%{mingw64_libdir}/qt6/mkspecs/modules/qt_lib_quickwidgets_private.pri
%{mingw64_libdir}/qt6/modules/LabsAnimation.json
%{mingw64_libdir}/qt6/modules/LabsFolderListModel.json
%{mingw64_libdir}/qt6/modules/LabsQmlModels.json
%{mingw64_libdir}/qt6/modules/LabsPlatform.json
%{mingw64_libdir}/qt6/modules/LabsSettings.json
%{mingw64_libdir}/qt6/modules/LabsSharedImage.json
%{mingw64_libdir}/qt6/modules/LabsStyleKit.json
%{mingw64_libdir}/qt6/modules/LabsStyleKitImpl.json
%{mingw64_libdir}/qt6/modules/LabsSynchronizer.json
%{mingw64_libdir}/qt6/modules/LabsWavefrontMesh.json
%{mingw64_libdir}/qt6/modules/PacketProtocolPrivate.json
%{mingw64_libdir}/qt6/modules/Qml.json
%{mingw64_libdir}/qt6/modules/QmlCompiler.json
%{mingw64_libdir}/qt6/modules/QmlCore.json
%{mingw64_libdir}/qt6/modules/QmlDebugPrivate.json
%{mingw64_libdir}/qt6/modules/QmlDesignSupport.json
%{mingw64_libdir}/qt6/modules/QmlDomPrivate.json
%{mingw64_libdir}/qt6/modules/QmlFormatPrivate.json
%{mingw64_libdir}/qt6/modules/QmlIntegration.json
%{mingw64_libdir}/qt6/modules/QmlLintPrivate.json
%{mingw64_libdir}/qt6/modules/QmlLocalStorage.json
%{mingw64_libdir}/qt6/modules/QmlMeta.json
%{mingw64_libdir}/qt6/modules/QmlModels.json
%{mingw64_libdir}/qt6/modules/QmlNetwork.json
%{mingw64_libdir}/qt6/modules/QmlPreviewPrivate.json
%{mingw64_libdir}/qt6/modules/QmlToolingSettingsPrivate.json
%{mingw64_libdir}/qt6/modules/QmlTypeRegistrarPrivate.json
%{mingw64_libdir}/qt6/modules/QmltcPrivate.json
%{mingw64_libdir}/qt6/modules/QmlWorkerScript.json
%{mingw64_libdir}/qt6/modules/QmlXmlListModel.json
%{mingw64_libdir}/qt6/modules/Quick.json
%{mingw64_libdir}/qt6/modules/QuickControls2.json
%{mingw64_libdir}/qt6/modules/QuickControls2Basic.json
%{mingw64_libdir}/qt6/modules/QuickControls2BasicStyleImpl.json
%{mingw64_libdir}/qt6/modules/QuickControls2FluentWinUI3.json
%{mingw64_libdir}/qt6/modules/QuickControls2FluentWinUI3StyleImpl.json
%{mingw64_libdir}/qt6/modules/QuickControls2Fusion.json
%{mingw64_libdir}/qt6/modules/QuickControls2FusionStyleImpl.json
%{mingw64_libdir}/qt6/modules/QuickControls2Imagine.json
%{mingw64_libdir}/qt6/modules/QuickControls2ImagineStyleImpl.json
%{mingw64_libdir}/qt6/modules/QuickControls2Impl.json
%{mingw64_libdir}/qt6/modules/QuickControls2Material.json
%{mingw64_libdir}/qt6/modules/QuickControls2MaterialStyleImpl.json
%{mingw64_libdir}/qt6/modules/QuickControls2Native.json
%{mingw64_libdir}/qt6/modules/QuickControls2Universal.json
%{mingw64_libdir}/qt6/modules/QuickControls2UniversalStyleImpl.json
%{mingw64_libdir}/qt6/modules/QuickControls2Windows.json
%{mingw64_libdir}/qt6/modules/QuickControls2WindowsStyleImpl.json
%{mingw64_libdir}/qt6/modules/QuickControlsTestUtilsPrivate.json
%{mingw64_libdir}/qt6/modules/QuickDialogs2.json
%{mingw64_libdir}/qt6/modules/QuickDialogs2QuickImpl.json
%{mingw64_libdir}/qt6/modules/QuickDialogs2Utils.json
%{mingw64_libdir}/qt6/modules/QuickEffects.json
%{mingw64_libdir}/qt6/modules/QuickLayouts.json
%{mingw64_libdir}/qt6/modules/QuickNativeStyle.json
%{mingw64_libdir}/qt6/modules/QuickParticles.json
%{mingw64_libdir}/qt6/modules/QuickShapes.json
%{mingw64_libdir}/qt6/modules/QuickShapesDesignHelpers.json
%{mingw64_libdir}/qt6/modules/QuickTemplates2.json
%{mingw64_libdir}/qt6/modules/QuickTest.json
%{mingw64_libdir}/qt6/modules/QuickTestUtilsPrivate.json
%{mingw64_libdir}/qt6/modules/QuickVectorImageGeneratorPrivate.json
%{mingw64_libdir}/qt6/modules/QuickVectorImageHelpers.json
%{mingw64_libdir}/qt6/modules/QuickVectorImage.json
%{mingw64_libdir}/qt6/modules/QuickWidgets.json
%{mingw64_libdir}/qt6/plugins/qmltooling/
%{mingw64_libdir}/qt6/qml/
%{mingw64_libdir}/qt6/sbom/%{qt_module}-%{qt_version}.spdx


%changelog
* Fri Dec 04 2026 Jan Grulich <jgrulich@redhat.com> - 6.12.1-1
- 6.12.1

* Wed Oct 21 2026 Jan Grulich <jgrulich@redhat.com> - 6.12.0-1
- 6.12.0

* Fri Aug 21 2026 Jan Grulich <jgrulich@redhat.com> - 6.11.2-1
- 6.11.2

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 6.11.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed May 13 2026 fornacis origin <fornacis.origin@gmail.com> - 6.11.1-2
- Activate build of VectorImage QML type by enabling qtsvg build dep

* Tue May 12 2026 Jan Grulich <jgrulich@redhat.com> - 6.11.1-1
- Update to 6.11.1

* Mon Apr 13 2026 Jan Grulich <jgrulich@redhat.com> - 6.11.0-1
- 6.11.0

* Tue Mar 31 2026 Jan Grulich <jgrulich@redhat.com> - 6.10.3-1
- 6.10.3

* Mon Feb 09 2026 Jan Grulich <jgrulich@redhat.com> - 6.10.2-1
- 6.10.2

* Tue Jan 20 2026 Fedora Release Engineering <releng@fedoraproject.org> - 6.10.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Sat Dec 27 2025 Sandro Mani <manisandro@gmail.com> - 6.10.1-2
- Add -qt6 suffix to qmltestrunner tool to avoid conflict with qt5-qtdeclarative

* Thu Nov 20 2025 Jan Grulich <jgrulich@redhat.com> - 6.10.1-1
- 6.10.1

* Tue Oct 07 2025 Jan Grulich <jgrulich@redhat.com> - 6.10.0-1
- 6.10.0

* Thu Oct 02 2025 Jan Grulich <jgrulich@redhat.com> - 6.10.0~rc-1
- Update 6.10.0 RC

* Tue Sep 02 2025 Sandro Mani <manisandro@gmail.com> - 6.9.2-1
- Update to 6.9.2

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 6.9.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Mon Jun 09 2025 Sandro Mani <manisandro@gmail.com> - 6.9.1-1
- Update to 6.9.1

* Fri Apr 04 2025 Sandro Mani <manisandro@gmail.com> - 6.9.0-1
- Update to 6.9.0

* Tue Feb 04 2025 Sandro Mani <manisandro@gmail.com> - 6.8.2-1
- Update to 6.8.2

* Fri Jan 17 2025 Fedora Release Engineering <releng@fedoraproject.org> - 6.8.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Sat Dec 07 2024 Sandro Mani <manisandro@gmail.com> - 6.8.1-1
- Update to 6.8.1

* Fri Oct 18 2024 Sandro Mani <manisandro@gmail.com> - 6.8.0-1
- Update to 6.8.0

* Thu Jul 18 2024 Fedora Release Engineering <releng@fedoraproject.org> - 6.7.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jul 03 2024 Sandro Mani <manisandro@gmail.com> - 6.7.2-1
- Update to 6.7.2

* Sat May 25 2024 Sandro Mani <manisandro@gmail.com> - 6.7.1-1
- Update to 6.7.1

* Mon Apr 08 2024 Sandro Mani <manisandro@gmail.com> - 6.7.0-1
- Update to 6.7.0

* Sat Feb 17 2024 Sandro Mani <manisandro@gmail.com> - 6.6.2-1
- Update to 6.6.2

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 6.6.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 6.6.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sat Dec 02 2023 Sandro Mani <manisandro@gmail.com> - 6.6.1-1
- Update to 6.6.1

* Tue Oct 17 2023 Sandro Mani <manisandro@gmail.com> - 6.6.0-1
- Update to 6.6.0

* Wed Oct 04 2023 Sandro Mani <manisandro@gmail.com> - 6.5.3-1
- Update to 6.5.3

* Sat Jul 29 2023 Sandro Mani <manisandro@gmail.com> - 6.5.2-1
- Update to 6.5.2

* Thu Jul 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 6.5.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Mon May 29 2023 Sandro Mani <manisandro@gmail.com> - 6.5.1-1
- Update to 6.5.1

* Thu Apr 06 2023 Sandro Mani <manisandro@gmail.com> - 6.5.0-1
- Update to 6.5.0

* Wed Mar 29 2023 Sandro Mani <manisandro@gmail.com> - 6.4.3-1
- Update to 6.4.3

* Tue Mar 28 2023 Sandro Mani <manisandro@gmail.com> - 6.4.2-1
- Update to 6.4.2

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 6.4.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Wed Jan 18 2023 Sandro Mani <manisandro@gmail.com> - 6.4.2-1
- Update to 6.4.2

* Fri Nov 25 2022 Sandro Mani <manisandro@gmail.com> - 6.4.1-1
- Update to 6.4.1

* Mon Aug 08 2022 Jan Grulich <jgrulich@redhat.com> - 6.3.1-4
- Backport upstream fix needed for Fedora MediaWriter on Windows

* Sat Jul 23 2022 Sandro Mani <manisandro@gmail.com> - 6.3.1-3
- Add version suffix to qmleasing to avoid conflict with qt5-qtdeclarative

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 6.3.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Mon Jul 18 2022 Sandro Mani <manisandro@gmail.com> - 6.3.1-1
- Update to 6.3.1

* Thu Apr 28 2022 Sandro Mani <manisandro@gmail.com> - 6.3.0-1
- Update to 6.3.0

* Wed Mar 30 2022 Sandro Mani <manisandro@gmail.com> - 6.2.3-3
- Add qt6 suffix to tools to avoid collision with qt5 tools

* Fri Mar 25 2022 Sandro Mani <manisandro@gmail.com> - 6.2.3-3
- Rebuild with mingw-gcc-12

* Sat Mar 05 2022 Sandro Mani <manisandro@gmail.com> - 6.2.3-2
- Re-enable s390x build

* Tue Feb 08 2022 Sandro Mani <manisandro@gmail.com> - 6.2.3-1
- Update to 6.2.3

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 6.2.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Tue Dec 14 2021 Sandro Mani <manisandro@gmail.com> - 6.2.2-1
- Update to 6.2.2

* Mon Nov 01 2021 Sandro Mani <manisandro@gmail.com> - 6.2.1-1
- Update to 6.2.1

* Sun Oct 03 2021 Sandro Mani <manisandro@gmail.com> - 6.2.0-1
- Update to 6.2.0

* Mon Sep 27 2021 Sandro Mani <manisandro@gmail.com> - 6.2.0-0.3.rc2
- Update to 6.2.0-rc2

* Wed Sep 22 2021 Sandro Mani <manisandro@gmail.com> - 6.2.0-0.2.rc
- Obsolete/provide mingw-qt6-qtquickcontrols2

* Wed Sep 22 2021 Sandro Mani <manisandro@gmail.com> - 6.2.0-0.1.rc
- Update to 6.2.0-rc

* Fri Aug 13 2021 Sandro Mani <manisandro@gmail.com> - 6.1.2-1
- Update to 6.1.2

* Mon Aug 09 2021 Sandro Mani <manisandro@gmail.com> - 6.1.1-2
- More detailed %%files

* Sat Jul 10 2021 Sandro Mani <manisandro@gmail.com> - 6.1.1-1
- Update to 6.1.1
