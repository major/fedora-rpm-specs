%global commit      cdfc873450f86376ffe5a1b2c4ab87bd53d107a8
%global date        20261205
%global shortcommit %{sub %{commit} 1 7}

%global libmonado_somajor 25
%global libmonado_sover   25.1.0

# archive tarballs have no .git, so provide the version banner ourselves
%global gitdesc     v%{libmonado_sover}-%{date}-g%{shortcommit}

# dependency arches
# results in perfetto tracing not enabled
%global percetto_arches    aarch64 x86_64
# results in handtracking not enabled for ix86
%global onnxruntime_arches aarch64 x86_64

# steamvr plugin directories
%ifarch %{ix86}
%global steamvr_bindir bin/linux32
%global openvr_bindir  bin
%else
%global steamvr_bindir bin/linux64
%global openvr_bindir  bin/linux64
%endif

Name:           monado
Version:        25.1.0^%{date}git%{shortcommit}
Release:        %autorelease
Summary:        The open source OpenXR runtime

License:        %{shrink:
                Apache-2.0 AND
                BSD-2-Clause AND
                BSD-3-Clause AND
                BSL-1.0 AND
                CC-BY-4.0 AND
                CC0-1.0 AND
                MIT AND
                Unlicense}
# License breakdown for the files that reach the binary packages:
#   Apache-2.0    src/external/glad, parts of src/xrt
#   BSD-2-Clause  src/external/hungarian
#   BSD-3-Clause  src/external/tinyceres, src/xrt/drivers/north_star,
#                 src/xrt/tracking/hand/mercury, SteamVR driver resources
#   BSL-1.0       most of src/xrt, src/external/{flexkalman,metrics}, doc/*.md
#   CC-BY-4.0     README.md, CONTRIBUTING.md
#   CC0-1.0       src/external/glad, doc/*.md
#   MIT           src/external/imgui, and src/external/glad/include/KHR/khrplatform.h,
#                 which is the Khronos variant of MIT using "Materials" for "Software"
#   Unlicense     src/external/imgui/imstb*, MIT OR Unlicense


URL:            https://gitlab.freedesktop.org/monado/monado
Source0:        %{url}/-/archive/%{commit}/%{name}-%{commit}.tar.gz#/%{name}-%{shortcommit}.tar.gz

# Use the system nanopb and stb_image_write instead of the bundled copies
Patch0:         monado-system-nanopb-stb.patch


BuildRequires:  cmake
BuildRequires:  nanopb-devel
BuildRequires:  stb_image_write-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  gcc-c++
BuildRequires:  glslc
BuildRequires:  ninja-build
BuildRequires:  pkgconfig(basalt)
BuildRequires:  pkgconfig(bluez)
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(dri)
BuildRequires:  pkgconfig(eigen3)
BuildRequires:  pkgconfig(glslang)
BuildRequires:  pkgconfig(gstreamer-1.0)
BuildRequires:  pkgconfig(gstreamer-app-1.0)
BuildRequires:  pkgconfig(gstreamer-video-1.0)
BuildRequires:  pkgconfig(hidapi-libusb)
BuildRequires:  pkgconfig(libavcodec)
BuildRequires:  pkgconfig(libbsd)
BuildRequires:  pkgconfig(libcjson)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libjpeg)
%ifarch %{onnxruntime_arches}
BuildRequires:  pkgconfig(libonnxruntime)
%endif
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(libusb-1.0)
BuildRequires:  pkgconfig(libuvc)
BuildRequires:  pkgconfig(nlohmann_json)
BuildRequires:  pkgconfig(opencv)
BuildRequires:  pkgconfig(openhmd)
BuildRequires:  pkgconfig(openvr)
BuildRequires:  pkgconfig(openxr)
%ifarch %{percetto_arches}
BuildRequires:  pkgconfig(percetto)
%endif
BuildRequires:  pkgconfig(realsense2)
BuildRequires:  pkgconfig(sdl2)
BuildRequires:  pkgconfig(survive)
BuildRequires:  pkgconfig(vulkan)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-eglstream)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(xrandr)
BuildRequires:  pkgconfig(zlib)

# Dlopened rather than linked, so they need a manual dependency.
Requires:       basalt-monado
Requires:       openxr

# Bundled copies under src/external that are compiled into the binaries.
Provides:       bundled(bcdec) = 0.97
Provides:       bundled(cimgui) = 1.92.5
Provides:       bundled(cimplot) = 0.17
Provides:       bundled(flexkalman)
Provides:       bundled(glad) = 2.0.8
Provides:       bundled(hungarian)
Provides:       bundled(imgui) = 1.92.5
Provides:       bundled(implot) = 0.17
Provides:       bundled(tinyceres)
Provides:       bundled(valve-file-vdf)

# libopenxr_monado.so is a dlopen-only module with no SONAME. It only lands in the
# loader path because %%{_libdir}/%%{name} is there for libmonado's sake, which makes
# RPM advertise it as if it were a linkable library. Nothing links against it.
%global __provides_exclude ^libopenxr_monado\\.so

ExclusiveArch:  aarch64 %{ix86} x86_64


%description
Monado is an open-source package for interacting with virtual and
augmented reality (collectively known as XR) hardware and software.

This package provides a runtime that aims to be a complete and conforming
implementation of the OpenXR API from Khronos. When used with the
"simulated" device driver, this package is conforming to OpenXR 1.0.


%package devel
Requires: %{name}%{?_isa} = %{version}-%{release}
Summary:  Development files for Monado

%description devel
Devel information for Monado.


%prep
%autosetup -n %{name}-%{commit} -p1


%build
%cmake -GNinja \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DCMAKE_INSTALL_LIBDIR=%{_lib}/%{name} \
  -DGIT_DESC:STRING=%{gitdesc} \
%ifarch %{percetto_arches}
  -DXRT_HAVE_PERCETTO:BOOL=ON \
  -DXRT_FEATURE_TRACING:BOOL=ON \
%else
  -DXRT_HAVE_PERCETTO:BOOL=OFF \
  -DXRT_FEATURE_TRACING:BOOL=OFF \
%endif

%cmake_build


%install
%cmake_install
# driver_monado.so is an arch-dependent ELF; move it to %%{_libdir} and
# leave a relative symlink so SteamVR can still find it at its expected path.
install -d %{buildroot}%{_libdir}/steamvr-monado/%{steamvr_bindir}
mv %{buildroot}%{_datadir}/steamvr-monado/%{steamvr_bindir}/driver_monado.so \
   %{buildroot}%{_libdir}/steamvr-monado/%{steamvr_bindir}/driver_monado.so
chmod 0755 %{buildroot}%{_libdir}/steamvr-monado/%{steamvr_bindir}/driver_monado.so
ln -sr %{buildroot}%{_libdir}/steamvr-monado/%{steamvr_bindir}/driver_monado.so \
   %{buildroot}%{_datadir}/steamvr-monado/%{steamvr_bindir}/driver_monado.so

# vrclient.so is an arch-dependent ELF; move it to %%{_libdir} and
# leave a relative symlink so SteamVR can still find it at its expected path.
install -d %{buildroot}%{_libdir}/st-openvr/%{openvr_bindir}
mv %{buildroot}%{_datadir}/st-openvr/%{openvr_bindir}/vrclient.so \
   %{buildroot}%{_libdir}/st-openvr/%{openvr_bindir}/vrclient.so
chmod 0755 %{buildroot}%{_libdir}/st-openvr/%{openvr_bindir}/vrclient.so
ln -sr %{buildroot}%{_libdir}/st-openvr/%{openvr_bindir}/vrclient.so \
   %{buildroot}%{_datadir}/st-openvr/%{openvr_bindir}/vrclient.so

# Configure to use the DSO linker for the runtime.
# https://docs.fedoraproject.org/en-US/packaging-guidelines/Unversioned_shared_objects/
install -m 0755 -vd %{buildroot}%{_sysconfdir}/ld.so.conf.d
echo "%{_libdir}/%{name}" > %{buildroot}%{_sysconfdir}/ld.so.conf.d/%{name}.conf

# Update manifest to point at ABI-stable name.
sed -i -r \
  -e 's|("MND_libmonado_path": ").*(")|\1../../../%{_lib}/%{name}/libmonado.so.%{libmonado_somajor}\2|' \
  %{buildroot}%{_datadir}/openxr/1/openxr_monado.json


%check
cd %{_vpath_builddir}
ctest --output-on-failure

%post
%systemd_user_post monado.service monado.socket

%preun
%systemd_user_preun monado.service monado.socket

%postun
%systemd_user_postun_with_restart monado.service

%files
%license LICENSE LICENSES/*
%doc CONTRIBUTING.md README.md doc/*.md
%caps(cap_sys_nice=eip) %{_bindir}/monado-service
%{_bindir}/monado-cli
%{_bindir}/monado-ctl
%{_bindir}/monado-gui
%dir %{_libdir}/%{name}
%{_libdir}/%{name}/libmonado.so.%{libmonado_somajor}
%{_libdir}/%{name}/libmonado.so.%{libmonado_sover}
%{_libdir}/%{name}/libopenxr_monado.so
%{_libdir}/steamvr-monado/
%{_datadir}/steamvr-monado/
%{_libdir}/st-openvr/
%{_datadir}/st-openvr/
%{_userunitdir}/monado.service
%{_userunitdir}/monado.socket
%{_datadir}/openxr/1/openxr_monado.json
%{_sysconfdir}/ld.so.conf.d/%{name}.conf


%files devel
%{_libdir}/%{name}/libmonado.so
%dir %{_includedir}/monado
%{_includedir}/monado/monado.h


%changelog
%autochangelog
