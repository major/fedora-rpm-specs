%global blender_api 5.3
%global macrosdir %{_rpmconfigdir}/macros.d
%global _without_bundled_deps 1
# current dies in debuginfo exceed the distro wide 50000000 and the x86_64 110000000
%global _dwz_max_die_limit             200000000
%global _dwz_max_die_limit_x86_64      200000000

# Build conditionals
%bcond clang      0   # Enable Blender's Clang library integration
%bcond draco      1   # Draco mesh compression support
%bcond fribidi    1   # Fribidi support
%bcond harfbuzz   1   # Harfbuzz support
%bcond ktx        0   # KTX Software support
%bcond llvm       0   # Enable Blender's optional LLVM integration
%bcond manifold   1   # Manifold support
%bcond manpage    1   # Generate manpage
%bcond materialx  1   # MaterialX support
%bcond meshoptimizer 1 # Meshoptimizer support
%bcond openvdb    1   # OpenVDB support
%bcond nanovdb    %{with openvdb} # NanoVDB support
# OpenTimelineIO 0.17 lacks the API required by Blender 5.3.
%bcond otio       0   # OpenTimelineIO import/export support
%bcond vulkan     1   # Vulkan rendering support

%if %{with clang} && %{without llvm}
%{error:--with clang requires --with llvm}
%endif

# Cycles and USD are available on Fedora's supported 64-bit little-endian
# architectures.
%ifarch x86_64 aarch64 ppc64le
%global cyclesflag ON
%else
%global cyclesflag OFF
%endif

# Embree and HIDAPI are available on x86_64 and aarch64.
%ifarch x86_64 aarch64
%bcond embree 1
%bcond hidapi 1
%bcond jolt   0   # Jolt Physics support
%bcond usd 1
%else
%bcond embree 0
%bcond hidapi 0
%bcond usd 0
%endif

# GPU kernel generation and OSL/path-guiding support are currently x86_64-only.
%ifarch x86_64
%bcond hip %{undefined flatpak}
%bcond hiprt %{with hip}
%bcond oidn 1
# Blender requires a SYCL compiler in addition to Level Zero. The Fedora
# buildroot currently lacks the required SYCL toolchain.
%bcond oneapi 0
%bcond openshading %{undefined flatpak}
%bcond opgl 1
%global llvm_compat 20
%else
%bcond hip 0
%bcond hiprt 0
%bcond oidn 0
%bcond oneapi 0
%bcond openshading 0
%bcond opgl 0
%endif

%if %{with hiprt} && %{without hip}
%{error:HIPRT requires HIP; use --without hiprt together with --without hip}
%endif

%if %{with nanovdb} && %{without openvdb}
%{error:NanoVDB requires OpenVDB; use --without nanovdb together with --without openvdb}
%endif

Name:           blender
Epoch:          1
Version:        5.3.1
Release:        %autorelease

Summary:        3D modeling, animation, rendering and post-production
# Blender source is under GPL-2.0-or-later by default
# Apache-2.0 for Blender Cycles rendering engine
# BSD License for Open Shading Language
# Zlib License for Bullets
# GPL-3.0-or-later for the whole project
# https://www.blender.org/about/license/
License:        %{shrink:
                Apache-2.0 AND
                BSD-3-Clause AND
                GPL-2.0-or-later AND
                GPL-3.0-or-later AND
                Zlib
                }
URL:            https://www.blender.org

Source0:        https://download.%{name}.org/source/%{name}-%{version}.tar.xz
# Custom RPM macros
Source1:        %{name}-macros-source

# Adapt Cycles logging to the system HIPRT API
Patch1:         %{name}-hiprt-log-level-upstream.patch

# Compatibility with Manifold 4.0.0, which removed MeshGL::tolerance.
Patch2:         %{name}-manifold-4.0-compat.patch

# Cycles: HIP: Make runtime dynamic loading optional
Patch3:         https://github.com/blender/blender/commit/eaa661c7072480bb2577bb8dd7de41d049e0e14f.patch

# Recognize the versioned system HIP runtime when checking HIPRT availability.
Patch4:         %{name}-hiprt-versioned-runtime.patch

# versions.cmake pins the libraries used for Blender's official precompiled
# dependency bundle. Those pins are tested versions, not general minimums for
# system libraries. Version constraints below are limited to requirements that
# Blender 5.3's CMake files enforce directly, plus its embedded-Python ABI
# baseline.
# https://projects.blender.org/blender/blender/src/branch/blender-v5.3-release/build_files/build_environment/cmake/versions.cmake
# https://projects.blender.org/blender/blender/src/branch/blender-v5.3-release/CMakeLists.txt

# Build requirements
%if %{with jolt}
BuildRequires:  cmake(Jolt)
%endif
%if %{with ktx}
BuildRequires:  cmake(Ktx) >= 4.4.2
%endif
BuildRequires:  cmake >= 3.21
BuildRequires:  cmake-rpm-macros
BuildRequires:  desktop-file-utils
BuildRequires:  fdupes
BuildRequires:  gcc-c++ >= 14
BuildRequires:  gettext
BuildRequires:  git-core
BuildRequires:  libharu-devel

# Conditional build deps
%if %{with clang}
BuildRequires:  clang%{?llvm_compat}-devel >= 17
%endif
%if %{with llvm}
BuildRequires:  llvm%{?llvm_compat}-devel
%endif

# Linker: use the default system linker on aarch64 to investigate missing BTI
# and GNU property notes reported by annocheck.
%ifnarch aarch64
BuildRequires:  mold
%endif

# System libraries
BuildRequires:  pkgconfig(blosc)
BuildRequires:  pkgconfig(eigen3)
BuildRequires:  pkgconfig(epoxy) >= 1.5.10
BuildRequires:  pkgconfig(expat)
BuildRequires:  pkgconfig(fmt)
BuildRequires:  glog-devel
BuildRequires:  pkgconfig(gmp)
%if %{with hidapi}
BuildRequires:  pkgconfig(hidapi-hidraw)
%endif
BuildRequires:  pkgconfig(jemalloc)
BuildRequires:  pkgconfig(libpcre2-32)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(pugixml)
BuildRequires:  pkgconfig(python3) >= 3.13
%if %{with vulkan}
BuildRequires:  pkgconfig(shaderc)
BuildRequires:  pkgconfig(vulkan)
BuildRequires:  pkgconfig(SPIRV-Headers)
%endif
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xt)
BuildRequires:  pkgconfig(xxf86vm)
# Required only for aarch64 architecture
%ifarch aarch64
BuildRequires:  sse2neon-devel
%endif

# Python stuff
BuildRequires:  python3dist(setuptools)
# In build_files/utils/make_bpy_wheel.py, the call to setuptools.setup has
# install_requires=["cython", "numpy", "requests", "zstandard"]; these are
# therefore both build-time and runtime dependencies.
BuildRequires:  python3dist(cattrs)
Requires:       python3dist(cattrs)
BuildRequires:  python3dist(cython)
Requires:       python3dist(cython)
BuildRequires:  python3dist(numpy)
Requires:       python3dist(numpy)
BuildRequires:  python3dist(requests)
Requires:       python3dist(requests)
BuildRequires:  python3dist(zstandard)
Requires:       python3dist(zstandard)
# In source/creator/CMakeLists.txt, an attempt is made to add direct
# dependencies on certifi, (chardet or charset_normalizer), idna, and urllib3,
# as indirect dependencies that enable necessary functionality in requests. As
# packaged, requests already has a hard dependency on charset_normalizer, idna,
# and urllib3 – and it would depend on certifi, but this is correctly patched
# out in favor of explicitly and unconditional using the system certificate
# bundle. We therefore do not need to add direct dependencies on any of the
# above.
#
# Many Python scripts that are installed, especially from the add-ons, depend
# on various external Python packages. As far as we know, there is no clear
# listing of these that we can use as a reference to generate depdendencies
# automatically. A listing appears in PYTHON_SUBPACKAGES in
# build_files/build_environment/install_linux_packages.py, but the entries are
# redundant with those appearing above.
#
# Some dependencies can be found easily because they are required for testing;
# others may be less obvious. In general, each should be both a BuildRequires
# (even if not used in testing, to avoid accidentally building a Blender
# package that builds from source but fails to install due to an unsatisfied
# Requires) and a Requires (so users are not faced with “No module named '...'”
# errors).
#
# Something like this can help search for possible dependencies:
#
# rpm2cpio blender-4.1.1-1.fc40.x86_64.rpm | pax -r
# p='^[[:blank:]]*(from[[:blank:]]+[^[:blank:]]+[[:blank:]]+)?import\b'
# rg -I -g '*.py' "${p}" ./usr | awk '{print $2}' | grep -vE '^\.' | sort -u |
#   tee imports.txt
#
# This is an imperfect heuristic, but the result is generally a list of
# absolute imports that might reflect external dependencies. Some come from
# Blender; many come from the Python standard library. Those that remain are
# candidates for this list.
#
# The ant_landscape add-on has a weak dependency (used only if available) on
# numexpr; so does the mesh_tissue add-on.
BuildRequires:  python3dist(numexpr)
Recommends:     python3dist(numexpr)
# The ant_landscape add-on has a weak dependency on psutil.
BuildRequires:  python3dist(psutil)
Recommends:     python3dist(psutil)
#
# The mesh_tissue add-on has a weak dependency on numba. Numba is not packaged
# for Fedora, and probably never will be, because it is tied closely to the
# implementation details of a particular Python interpreter version, and can
# take six months to a year to support a new Python release.
# BuildRequires:  python3dist(numba)
# Recommends:     python3dist(numba)
# Only if numba is not available (see above), the mesh_tissue add-on falls back
# to using ensurepip to install pip, and then using pip to try to install numba
# from PyPI into the user site-packages. This *might* work. It is probably
# better if pip is already available.
BuildRequires:  python3dist(pip)
Recommends:     python3dist(pip)
#
# The io_mesh_uv_layout add-on has a weak dependency on OpenImageIO. Currently,
# the OpenImageIO package does not produce the necessary Python metadata for a
# dependency on python3dist(openimageio) to work.
BuildRequires:  python3-openimageio
Recommends:     python3-openimageio
#
# The io_export_dxf add-on requires pydevd (PyDev.Debugger,
# https://pypi.org/project/pydevd/) for debugging when the BLENDER_DEBUG
# environment variable is set. Since this is a debug-only dependency, we would
# choose not to add it even if it were packaged.
#
# The io_import_dxf add-on has a weak dependency on pyproj.
BuildRequires:  python3dist(pyproj)
Recommends:     python3dist(pyproj)
#
# %%{_datadir}/blender/%%{blender_api}/scripts/modules/bl_i18n_utils/utils_spell_check.py
# has "import enchant", but we judge that these scripts are really for people
# working on the translations, and should not be required in normal uses of the
# RPM package.

# Compression stuff
BuildRequires:  pkgconfig(liblzma)
BuildRequires:  pkgconfig(lzo2)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(libzstd)

# 3D modeling stuff
BuildRequires:  cmake(ceres)
BuildRequires:  flexiblas-devel
%if %{with draco}
BuildRequires:  cmake(draco)
BuildRequires:  draco-static
%endif
%if %{with embree}
BuildRequires:  cmake(embree) >= 4.0.0
%endif
%if %{with manifold}
BuildRequires:  pkgconfig(manifold)
BuildRequires:  polyclipping2-devel
%endif
%if %{with materialx}
BuildRequires:  cmake(materialx)
BuildRequires:  materialx-data
BuildRequires:  python3-materialx
%endif
%if %{with meshoptimizer}
BuildRequires:  cmake(meshoptimizer)
%endif
BuildRequires:  metis-devel
BuildRequires:  opensubdiv-devel >= 3.4.4
%if %{with openshading}
# Blender invokes the OSL shader compiler during the build.
BuildRequires:  %{_bindir}/oslc
BuildRequires:  OpenImageIO-plugin-osl
BuildRequires:  openshadinglanguage-common-headers >= 1.13.4
BuildRequires:  pkgconfig(oslcomp) >= 1.13.4
%endif
%if %{with oidn}
BuildRequires:  cmake(OpenImageDenoise) >= 2.5.1
%endif
%if %{with opgl}
BuildRequires:  cmake(openpgl)
%endif
BuildRequires:  pkgconfig(fftw3)
BuildRequires:  pkgconfig(ftgl)
BuildRequires:  pkgconfig(glut)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(glu)
BuildRequires:  openxr-libs
BuildRequires:  pkgconfig(openxr)
BuildRequires:  pkgconfig(xi)
BuildRequires:  pkgconfig(xrender)
BuildRequires:  pkgconfig(ode)
%if %{with usd}
BuildRequires:  cmake(pxr)
%endif
BuildRequires:  pkgconfig(xproto)

# Picture/Video stuff
BuildRequires:  cmake(Alembic)
BuildRequires:  ffmpeg-free-devel >= 5.1.2
BuildRequires:  lame-devel
BuildRequires:  libspnav-devel
%if %{with nanovdb}
BuildRequires:  openvdb-nanovdb-devel
%endif
%if %{with openvdb}
BuildRequires:  openvdb-devel
%endif
BuildRequires:  pkgconfig(libavdevice)
BuildRequires:  pkgconfig(libavformat)
BuildRequires:  pkgconfig(libheif)
BuildRequires:  pkgconfig(libjpeg)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libtiff-4)
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(openjph)
BuildRequires:  pkgconfig(theora)
BuildRequires:  pkgconfig(thorvg-1)
BuildRequires:  pkgconfig(vpx)
BuildRequires:  cmake(Imath)
# Blender 5.3 requires OpenColorIO 2.3 or newer.
BuildRequires:  cmake(OpenColorIO) >= 2.3.0
BuildRequires:  cmake(OpenEXR)
BuildRequires:  cmake(OpenImageIO) > 3.0
%if %{with otio}
# Requires an OTIO revision compatible with Blender 5.3, not Fedora 0.17.
BuildRequires:  cmake(OpenTimelineIO)
%endif
BuildRequires:  pkgconfig(libopenjp2)
BuildRequires:  pkgconfig(tbb)
BuildRequires:  potrace-devel

# Audio stuff
BuildRequires:  jack-audio-connection-kit-devel
BuildRequires:  pkgconfig(ao)
BuildRequires:  pkgconfig(flac)
BuildRequires:  pkgconfig(freealut)
BuildRequires:  pkgconfig(libpipewire-0.3) >= 1.1.0
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(ogg)
BuildRequires:  pkgconfig(opus)
BuildRequires:  pkgconfig(rubberband)
BuildRequires:  pkgconfig(samplerate)
BuildRequires:  pkgconfig(sndfile)
BuildRequires:  pkgconfig(vorbis)

# Typography stuff
BuildRequires:  fontpackages-devel
%if %{with fribidi}
BuildRequires:  pkgconfig(fribidi)
%endif
BuildRequires:  pkgconfig(freetype2)
%if %{with harfbuzz}
BuildRequires:  pkgconfig(harfbuzz)
%endif
BuildRequires:  pkgconfig(tinyxml)
# Appstream stuff
BuildRequires:  libappstream-glib

# HIP stuff
# https://developer.blender.org/docs/handbook/building_blender/cycles_gpu_binaries/#linux
%if %{with hip}
%if %{with hiprt}
BuildRequires:  hiprt-devel
%endif
BuildRequires:  hipcc
BuildRequires:  rocm-core
BuildRequires:  rocm-device-libs
BuildRequires:  rocm-hip-devel
BuildRequires:  rocm-runtime-devel
%endif

# OneAPI stuff
%if %{with oneapi}
BuildRequires:  intel-level-zero-gpu-raytracing
BuildRequires:  pkgconfig(level-zero)
BuildRequires:  pkgconfig(vpl)
%endif

Requires:       hicolor-icon-theme
Requires:       rsms-inter-fonts
Requires:       shared-mime-info
Provides:       blender(ABI) = %{blender_api}

# Starting from 2.90, Blender supports only 64-bits architectures
# Starting from 5.0.0, Blender dropped big endian support impacting s390x arch
# https://projects.blender.org/blender/blender/commit/bc80ef136e8af0a355d234205ed6c7b0acaa84ab
ExcludeArch:    %{ix86} %{arm} s390x

%description
Blender is the essential software solution you need for 3D, from modeling,
animation, rendering and post-production to interactive creation and playback.

%package rpm-macros
Summary:        RPM macros for third-party blender addons
BuildArch:      noarch

%description rpm-macros
Provides RPM macros for creating third-party addon packages for Blender.

%prep
%autosetup -p1

# System integration fixes
rm -f build_files/cmake/Modules/FindOpenJPEG.cmake
%py3_shebang_fix .
sed -i "s/date_time/date_time python%{python3_version_nodots}/" \
        build_files/cmake/platform/platform_unix.cmake

%build
%if %{with hip}
HIP_PATH=$(hipconfig -p)
HIP_CLANG_PATH=$(hipconfig -l)
export HIP_PATH HIP_CLANG_PATH
%endif

# Non-portable installs do not install Blender's CPU-check helper. Blender's
# legacy FindGflags module conflicts with the gflags state imported by Ceres on
# Fedora, so use Blender's bundled gflags as Fedora's package does. Ceres still
# uses the system gflags library through its own imported target. Hydra requires
# USD, so keep both options synchronized on architectures where USD is disabled.
%cmake \
    -DBUILD_SHARED_LIBS=OFF \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_SKIP_RPATH=ON \
    -DPYTHON_VERSION=%{python3_version} \
    -DWITH_COMPILER_CCACHE=OFF \
%ifarch aarch64
    -DWITH_LINKER_MOLD=OFF \
    -DWITH_LINKER_LLD=OFF \
%else
    -DWITH_LINKER_MOLD=ON \
%endif
    -DWITH_CLANG=%{with clang} \
    -DWITH_CYCLES=%{cyclesflag} \
    -DWITH_EMBREE=%{with embree} \
    -DWITH_CYCLES_EMBREE=%{with embree} \
    -DWITH_CYCLES_DEVICE_OPTIX=OFF \
    -DWITH_CYCLES_DEVICE_HIP=%{with hip} \
    -DWITH_CYCLES_DEVICE_HIPRT=%{with hiprt} \
    -DWITH_CYCLES_HIP_BINARIES=%{with hip} \
    -DWITH_CYCLES_DEVICE_ONEAPI=%{with oneapi} \
    -DWITH_CYCLES_ONEAPI_BINARIES=%{with oneapi} \
    -DWITH_CYCLES_OSL=%{with openshading} \
    -DWITH_CYCLES_PATH_GUIDING=%{with opgl} \
    -DWITH_DRACO=%{with draco} \
    -DWITH_CPU_CHECK=OFF \
%if %{with hip}
    -DWITH_HIP_DYNLOAD=OFF \
%endif
    -DWITH_INSTALL_PORTABLE=OFF \
    -DWITH_JOLT=%{with jolt} \
    -DWITH_KTX=%{with ktx} \
    -DWITH_LLVM=%{with llvm} \
    -DWITH_MANIFOLD=%{with manifold} \
    -DWITH_MESHOPTIMIZER=%{with meshoptimizer} \
    -DWITH_NANOVDB=%{with nanovdb} \
    -DWITH_OPENIMAGEDENOISE=%{with oidn} \
    -DWITH_OPENTIMELINEIO=%{with otio} \
    -DWITH_OPENVDB=%{with openvdb} \
    -DWITH_OPENVDB_BLOSC=%{with openvdb} \
    -DWITH_PYTHON_INSTALL=OFF \
    -DWITH_STRICT_BUILD_OPTIONS=ON \
    -DWITH_SYSTEM_AUDASPACE=OFF \
    -DWITH_SYSTEM_BULLET=OFF \
    -DWITH_SYSTEM_GFLAGS=OFF \
    -DWITH_SYSTEM_GLOG=ON \
    -DWITH_VULKAN_BACKEND=%{with vulkan} \
    -DWITH_DOC_MANPAGE=%{with manpage} \
    -DWITH_FRIBIDI=%{with fribidi} \
    -DWITH_HARFBUZZ=%{with harfbuzz} \
    -DWITH_HYDRA=%{with usd} \
    -DWITH_MATERIALX=%{with materialx} \
%if %{with openshading}
    -DOSL_COMPILER=%{_bindir}/oslc \
%endif
%if %{with usd}
    -DWITH_USD=ON \
    -DUSD_LIBRARY=%{_libdir}/libusd_ms.so \
%else
    -DWITH_USD=OFF \
%endif
    -D_ffmpeg_INCLUDE_DIR=$(pkg-config --variable=includedir libavformat) \
%if %{with embree}
    -DEMBREE_INCLUDE_DIR=%{_includedir} \
%endif
    -DXR_OPENXR_SDK_LOADER_LIBRARY=%{_libdir}/libopenxr_loader.so.1 \
%if %{with hip}
    -DHIP_HIPCC_EXECUTABLE=%{_bindir}/hipcc \
%endif
    -DWITH_LIBS_PRECOMPILED=OFF \
    -Wno-dev

%cmake_build

%install
%cmake_install

# RPM macros
mkdir -p %{buildroot}%{macrosdir}
install -pm 0644 %{SOURCE1} %{buildroot}%{macrosdir}/macros.%{name}
sed -i 's/@VERSION@/%{blender_api}/g' \
    %{buildroot}%{macrosdir}/macros.%{name}

# Metainfo
install -pm 0644 -D \
    release/freedesktop/org.%{name}.Blender.metainfo.xml \
    %{buildroot}%{_metainfodir}/org.%{name}.Blender.metainfo.xml

# Localization
%find_lang %{name}

# Remove documentation installed by upstream; packaged from sources instead
rm -rf %{buildroot}%{_docdir}/%{name}

# Deduplicate installed Blender data
%fdupes %{buildroot}%{_datadir}/%{name}/%{blender_api}

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/org.%{name}.Blender.metainfo.xml

# Validate startup and embedded Python without a graphical session.
export BLENDER_SYSTEM_RESOURCES=%{buildroot}%{_datadir}/%{name}/%{blender_api}
export BLENDER_USER_RESOURCES=$(mktemp -d)
trap 'rm -rf "$BLENDER_USER_RESOURCES"' EXIT

%{buildroot}%{_bindir}/%{name} --background --factory-startup --version
%{buildroot}%{_bindir}/%{name} --background --factory-startup \
    -noaudio \
    --python-exit-code 1 \
    --python-expr 'import bpy; print(bpy.app.version_string)'

%files -f %{name}.lang
%license COPYING doc/license/*-license.txt release/text/copyright.txt
%doc release/text/readme.html
%{_bindir}/%{name}{,-thumbnailer}
%{_datadir}/applications/%{name}.desktop
%dir %{_datadir}/%{name}
%dir %{_datadir}/%{name}/%{blender_api}
%dir %{_datadir}/%{name}/%{blender_api}/datafiles
%{_datadir}/%{name}/%{blender_api}/datafiles/assets/
%{_datadir}/%{name}/%{blender_api}/datafiles/colormanagement/
%{_datadir}/%{name}/%{blender_api}/datafiles/fonts/
%{_datadir}/%{name}/%{blender_api}/datafiles/icons/
%dir %{_datadir}/%{name}/%{blender_api}/datafiles/locale
%{_datadir}/%{name}/%{blender_api}/datafiles/locale/languages
%dir %{_datadir}/%{name}/%{blender_api}/datafiles/locale/*/
%dir %{_datadir}/%{name}/%{blender_api}/datafiles/locale/*/LC_MESSAGES/
%{_datadir}/%{name}/%{blender_api}/datafiles/studiolights/
%{_datadir}/%{name}/%{blender_api}/extensions/
%{_datadir}/%{name}/%{blender_api}/scripts/
%if %{with draco}
# Blender deliberately installs the glTF Draco bridge below /usr/lib rather
# than the multilib library directory.
%{_prefix}/lib/%{name}/
%endif
%{_datadir}/icons/hicolor/*/apps/%{name}*.*
%{_metainfodir}/org.%{name}.Blender.metainfo.xml
%if %{with manpage}
%{_mandir}/man1/%{name}.1*
%endif

%files rpm-macros
%{macrosdir}/macros.%{name}

%changelog
%autochangelog
