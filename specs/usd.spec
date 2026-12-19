# Limit compilation parallelism to avoid OOM on Koji builders.
%global _smp_tasksize_proc 6144

# We hard-code the ABI version here, even though it can be derived from the
# package version, as a reminder of the need to rebuild dependent packages on
# every update. See additional notes near the downstream ABI versioning patch.
# It should be 0.MAJOR.MINOR without leading zeros, e.g. 22.03 → 0.22.3.
%global downstream_so_version 0.26.8

%bcond alembic       1
%bcond draco         1
%bcond embree        1
%bcond jemalloc      0
%bcond materialx     1
%bcond openshading   1
%bcond openvdb       1
%bcond ocio          1
%bcond oiio          1
%bcond ptex          1
%bcond usdview       1
# TODO: Figure out how to re-enable the tests. Currently these want to install
# into /usr/tests, and there are issues with the launchers finding the
# command-line tools in the buildroot.
%bcond ctest         0

Name:           usd
Version:        26.08
Release:        %autorelease
Summary:        3D VFX pipeline interchange file format

# The entire source is Pixar except:
#
# Apache-2.0:
#   - pxr/imaging/hgiVulkan/spirv_reflect.{cpp,h}
#   - pxr/imaging/plugin/hdEmbree/pxrPbrt/pbrtUtils.h
#   - pxr/imaging/plugin/hdEmbree/pxrIES/pxr-IES.patch
#   - pxr/imaging/plugin/hdEmbree/pxrIES/ies.{cpp,h}
# BSD-3-Clause:
#   - pxr/base/gf/ilmbase_*
#   - pxr/base/js/rapidjson/msinttypes/ (removed in %%prep)
#   - pxr/base/tf/pxrCLI11/ (removed in %%prep)
#   - pxr/base/tf/pxrDoubleConversion/ (removed in %%prep)
#   - pxr/imaging/plugin/hioOpenEXR/OpenEXR/OpenEXRCore/
#   - pxr/imaging/plugin/hioAvif/AVIF/src/src-libyuv/
# BSD-2-Clause:
#   - pxr/base/tf/pxrLZ4/ (removed in %%prep)
#   - pxr/imaging/plugin/hioAvif/AVIF/, except
#     pxr/imaging/plugin/hioAvif/AVIF/src/src-libyuv/;
#     pxr/imaging/plugin/hioAvif/AVIF/src/avif_obu.c has a different copyright
#   - pxr/imaging/plugin/hioAvif/aom/
# BSL-1.0:
#   - pxr/external/boost/
# MIT:
#   - docs/doxygen/doxygen-awesome-css/ (removed in %%prep)
#   - pxr/base/js/rapidjson/, except pxr/base/js/rapidjson/msinttypes/ (both
#     removed in %%prep)
#   - pxr/base/pegtl/
#   - pxr/base/tf/pxrTslRobinMap/
#   - pxr/imaging/garch/khrplatform.h
#   - pxr/imaging/hgiVulkan/vk_mem_alloc.h
#   - pxr/imaging/plugin/hioOpenEXR/OpenEXR/deflate/ (removed in %%prep)
#   - third_party/renderman/plugin/rmanArgsParser/pugixml/ (removed in %%prep)
# MIT OR Unlicense:
#   - pxr/imaging/hio/stb/
# Pixar AND GPL-3.0-or-later WITH Bison-exception-2.2:
#   - pxr/usd/sdf/path.tab.{cpp,h}
#   - pxr/usd/sdf/textFileFormat.tab.{cpp,h}
#   - third_party/renderman/plugin/hdPrman/virtualStructConditionalGrammar.tab.{cpp,h}
#
# Additionally, the following would be listed above but are removed in %%prep:
#
# Apache-2.0:
#   - pxr/usdImaging/usdviewq/fonts/Roboto_Mono/
#   - pxr/usdImaging/usdviewq/fonts/Roboto/
# MIT:
#   - docs/doxygen/doxygen-awesome-css/ (except doxygen-awesome-darkmode-toggle.js)
# MIT AND Apache-2.0:
#   - docs/doxygen/doxygen-awesome-css/doxygen-awesome-darkmode-toggle.js
#
# (Certain build system files are also under licenses other than Apache-2.0, but
# do not contribute their license terms to the built RPMs.)
#
# Note that the license assigned the SPDX identifier Pixar was later officially
# named Tomorrow Open Source Technology License 1.0, TOST-1.0, with no change
# to its terms.
License:        %{shrink:
    Pixar AND
    Apache-2.0 AND
    BSD-3-Clause AND
    BSD-2-Clause AND
    BSL-1.0 AND
    MIT AND
    (MIT OR Unlicense) AND
    (Pixar AND GPL-3.0-or-later WITH Bison-exception-2.2)
    }
URL:            http://www.openusd.org/
%global forgeurl https://github.com/PixarAnimationStudios/OpenUSD
Source0:        %{forgeurl}/archive/v%{version}/OpenUSD-%{version}.tar.gz
Source1:        org.openusd.usdview.desktop

# Downstream-only: add an SONAME version
#
# Upstream was asked about .so versioning and setting SONAME properly and
# seemed unprepared to handle the request:
# https://github.com/PixarAnimationStudios/USD/issues/1259#issuecomment-657120216
#
# A patch was offered:
# https://github.com/PixarAnimationStudios/USD/issues/1387
# but it was not sufficient for the general case, since (1) it only handled the
# monolithic build, and (2) it derived the .so version from PXR_MAJOR_VERSION,
# which is *not* reliably bumped on API or ABI changes, and currently is still
# zero.
#
# We will therefore probably need to keep doing downstream .so versioning for
# the foreseeable future. Currently we are assuming that the ABI is likely to
# change on every release (an appropriate assumption for a large C++ project
# with no ABI stability policy), so we build the .so version from the project
# version. Note that the “hidden” major version is zero, so this complies with
# the “0.” prefix recommended in the packaging guidelines.
#
# https://docs.fedoraproject.org/en-US/packaging-guidelines/#_downstream_so_name_versioning
#
# A known defect of this patch is that it causes the hdTiny.so example plugin
# to be versioned as well, which is undesired. This is not a serious problem
# because we do not want to package the built plugin anyway. (It should not be
# built with -DPXR_BUILD_EXAMPLES=OFF, but it is.)
Patch:          0001-Downstream-only-add-an-SONAME-version.patch

# Downstream-only: use Valgrind macro instead of inline assembly
#
# Upstream already has a plan to make this change, but is waiting to be
# able to add a build dependency on valgrind-devel. We have no such
# obstacle, and this change fixes the inline assembly failing to compile
# on aarch64.
Patch:          0001-Downstream-only-use-Valgrind-macro-instead-of-inline.patch

# Downstream-only: use the system double-conversion library
Patch:          0001-Downstream-only-use-the-system-double-conversion-lib.patch
# Downstream-only: use the system lz4 library
Patch:          0002-Downstream-only-use-the-system-lz4-library.patch
# Downstream-only: use the system pugixml library
Patch:          0003-Downstream-only-use-the-system-pugixml-library.patch
# Downstream-only: use the system rapidjson library
Patch:          0004-Downstream-only-use-the-system-rapidjson-library.patch
# Downstream-only: use the system libdeflate library
Patch:          0005-Downstream-only-use-the-system-libdeflate.patch
# Downstream-only: use the system libavif library
Patch:          0006-Downstream-only-use-the-system-libavif.patch

# Backport fixes for CVE-2025-64181 etc. in OpenEXRCore
# https://github.com/PixarAnimationStudios/OpenUSD/pull/3903
Patch:          %{forgeurl}/pull/3903.patch

# tf: Python 3.13 simultaneously deprecates PyWeakref_GetObject and introduces
# its replacement PyWeakref_GetRef.  PyWeakref_GetObject will be removed in
# Python 3.15.  Add a Tf_PyWeakrefGetRef shim to pyUtils.h that calls
# PyWeakRef_GetRef directly on >=3.13, and mimics its behavior on <3.13.  Port
# pxr's PyWeakref_GetObject callers to use Tf_PyWeakrefGetRef.
#
# https://github.com/PixarAnimationStudios/OpenUSD/commit/cd3b9c9f031fdface3423ff7a89995dadf4b73aa
#
# Fixes:
#
# PyWeakref_GetObject removed in Python 3.15
# https://github.com/PixarAnimationStudios/OpenUSD/issues/3966
#
# Fixes RHBZ#2433881.
Patch:          %{forgeurl}/commit/cd3b9c9f031fdface3423ff7a89995dadf4b73aa.patch

BuildSystem:    cmake

%if %{with jemalloc}
BuildOption(conf): -DPXR_MALLOC_LIBRARY='%{_libdir}/libjemalloc.so'
%endif

BuildOption(conf): -DCMAKE_CXX_FLAGS_RELEASE="${CXXFLAGS-} ${extra_flags}"
BuildOption(conf): -DCMAKE_CXX_STANDARD=17
BuildOption(conf): -DCMAKE_C_FLAGS_RELEASE="${CFLAGS-} ${extra_flags}"
BuildOption(conf): -DCMAKE_EXE_LINKER_FLAGS="${LDFLAGS}"
BuildOption(conf): -DCMAKE_SHARED_LINKER_FLAGS="${LDFLAGS}"
BuildOption(conf): -DCMAKE_SKIP_INSTALL_RPATH=ON
BuildOption(conf): -DCMAKE_SKIP_RPATH=ON
BuildOption(conf): -DCMAKE_VERBOSE_MAKEFILE=ON

BuildOption(conf): -DPXR_BUILD_HTML_DOCUMENTATION=FALSE
BuildOption(conf): -DPXR_BUILD_PYTHON_DOCUMENTATION=FALSE
BuildOption(conf): -DPXR_BUILD_EXAMPLES=OFF
BuildOption(conf): -DPXR_BUILD_IMAGING=ON
BuildOption(conf): -DPXR_BUILD_MONOLITHIC=ON
BuildOption(conf): -DPXR_BUILD_TESTS:BOOL=%{with ctest}
BuildOption(conf): -DPXR_BUILD_TUTORIALS=OFF
BuildOption(conf): -DPXR_BUILD_USD_IMAGING=ON
BuildOption(conf): -DPXR_BUILD_EXEC=ON
BuildOption(conf): -DPXR_BUILD_USD_TOOLS=ON
BuildOption(conf): -DPXR_BUILD_USDVIEW:BOOL=%{with usdview}

BuildOption(conf): -DPXR_BUILD_ALEMBIC_PLUGIN:BOOL=%{with alembic}
BuildOption(conf): -DPXR_BUILD_DRACO_PLUGIN:BOOL=%{with draco}
BuildOption(conf): -DPXR_BUILD_EMBREE_PLUGIN:BOOL=%{with embree}
BuildOption(conf): -DPXR_BUILD_OPENCOLORIO_PLUGIN:BOOL=%{with ocio}
BuildOption(conf): -DPXR_BUILD_OPENIMAGEIO_PLUGIN:BOOL=%{with oiio}
BuildOption(conf): -DPXR_BUILD_PRMAN_PLUGIN=OFF

BuildOption(conf): -DPXR_ENABLE_OPENVDB_SUPPORT:BOOL=%{with openvdb}
BuildOption(conf): -DPXR_ENABLE_HDF5_SUPPORT=ON
BuildOption(conf): -DPXR_ENABLE_PTEX_SUPPORT:BOOL=%{with ptex}
BuildOption(conf): -DPXR_ENABLE_OSL_SUPPORT:BOOL=%{with openshading}
BuildOption(conf): -DPXR_ENABLE_MALLOCHOOK_SUPPORT=OFF
BuildOption(conf): -DPXR_ENABLE_MATERIALX_SUPPORT:BOOL=%{with materialx}
BuildOption(conf): -DPXR_ENABLE_PYTHON_SUPPORT=ON

BuildOption(conf): -DPXR_INSTALL_LOCATION="%{_libdir}/usd/plugin"

BuildOption(conf): -DPXR_VALIDATE_GENERATED_CODE=OFF

BuildOption(conf): -DPYSIDEUICBINARY:PATH=pyside6-uic
BuildOption(conf): -DPYSIDE_AVAILABLE=ON
BuildOption(conf): -DPYTHON_EXECUTABLE=%{python3}

BuildRequires:  gcc-c++

BuildRequires:  dos2unix
BuildRequires:  help2man

BuildRequires:  pkgconfig(blosc)
BuildRequires:  pkgconfig(dri)
BuildRequires:  hdf5-devel
BuildRequires:  cmake(OpenSubdiv)
BuildRequires:  pkgconfig(tbb)
# This seems to be an indirect dependency, probably through OpenSubdiv.
# Ideally, everything would take care of its own dependencies, and we wouldn’t
# have to specify it directly, but we haven’t studied the problem closely
# enough to propose a fix.
BuildRequires:  pkgconfig(OpenCL)
# Unbundled:
BuildRequires:  cmake(double-conversion)
BuildRequires:  pkgconfig(liblz4)
BuildRequires:  cli11-devel cli11-static
BuildRequires:  cmake(pugixml)
BuildRequires:  rapidjson-devel rapidjson-static
BuildRequires:  robin-map-devel robin-map-static
BuildRequires:  pkgconfig(libdeflate)
# Unbundling this means we also use external versions of libaom and libyuv.
BuildRequires:  pkgconfig(libavif)

BuildRequires:  cmake(Imath) >= 3.0

# Introduced by 0001-Downstream-only-use-Valgrind-macro-instead-of-inline.patch
BuildRequires:  valgrind-devel

%if %{with alembic}
BuildRequires:  cmake(Alembic)
%endif

%if %{with draco}
BuildRequires:  draco-devel
%endif

%if %{with embree}
BuildRequires:  embree-devel
%endif

%if %{with jemalloc}
BuildRequires:  pkgconfig(jemalloc)
%endif

%if %{with materialx}
BuildRequires:  cmake(materialx)
BuildRequires:  materialx-data
BuildRequires:  pkgconfig(xt)
BuildRequires:  python3-materialx
%endif

%if %{with ocio}
BuildRequires:  cmake(OpenColorIO)
%endif

%if %{with oiio}
BuildRequires:  cmake(OpenImageIO) > 3.0
%endif

%if %{with openshading}
BuildRequires:  openshadinglanguage
BuildRequires:  pkgconfig(oslexec)
%endif

%if %{with openvdb}
BuildRequires:  openvdb-devel
%endif

%if %{with ptex}
BuildRequires:  cmake(ptex)
%endif

# Header-only library: -static is for tracking per guidelines
#
# Enforce the the minimum EVR to contain fixes for all of:
# CVE-2021-28021
# CVE-2021-42715
# CVE-2021-42716
# CVE-2022-28041
# CVE-2023-43898
# CVE-2023-45661
# CVE-2023-45662
# CVE-2023-45663
# CVE-2023-45664
# CVE-2023-45666
# CVE-2023-45667
# https://github.com/nothings/stb/issues/1860
# https://github.com/nothings/stb/issues/1861
BuildRequires:  stb_image-static >= 2.30^20251025gitf1c79c0-2
BuildRequires:  stb_image_write-static >= 1.16
BuildRequires:  stb_image_resize-static >= 0.97

Requires:       usd-libs%{?_isa} = %{version}-%{release}
Requires:       python3-usd%{?_isa} = %{version}-%{release}

# This package is only available for x86_64 and aarch64
# Will fail to build on other architectures
# https://bugzilla.redhat.com/show_bug.cgi?id=1960848
#
# Note that pxr/base/arch/assumptions.cpp explicitly tests the machine is not
# big-endian, and pxr/base/arch/defines.h explicitly enforces x86_64 or ARM64.
ExclusiveArch:  %{arm64} %{x86_64}

%description
Universal Scene Description (USD) is a time-sampled scene
description for interchange between graphics applications.


%package        libs
Summary:        Universal Scene Description library

# Filed ticket to convince upstream to use system libraries
#   Use system libraries instead of bundling them when possible
#   https://github.com/PixarAnimationStudios/USD/issues/1490
# See also:
#   Path to using external/system copies of OpenEXRCore and libdeflate?
#   https://github.com/PixarAnimationStudios/OpenUSD/issues/2619
# Version from: pxr/base/gf/ilmbase_half.README
#
# This is difficult to unbundle even in the manner of double-conversion: code
# that uses the half type is compatible with ilmbase version 2 (as packaged in
# openexr2) rather than version 3 (as packaged in the ilmbase package).
# Unfortunately, we need cmake(Imath) elsewhere in the package, and this comes
# from the imath package (version 3), which conflicts with the imath version 2
# libraries included with openexr2. So this will not be possible until the
# surrounding code is patched (upstream or downstream) for compatibility with
# ilmbase version 3, something we’re currently not willing to attempt.
Provides:       bundled(ilmbase) = 2.5.3
# Version from: pxr/base/pegtl/pegtl/version.hpp
# Currently, Fedora’s PEGTL is too old:
# https://bugzilla.redhat.com/show_bug.cgi?id=1902427
Provides:       bundled(PEGTL) = 3.2.7
# Version from
# pxr/imaging/plugin/hioOpenEXR/OpenEXR/OpenEXRCore/openexr_version.h
# From pxr/imaging/plugin/hioOpenEXR/OpenEXR/README.md:
#   A few changes are still in progress to upstreamed to the OpenEXR project,
#   but these are minor, and otherwise, almost all differences between the
#   interred OpenEXRCore and the official OpenEXR repo are consolidated to the
#   openexr_conf.h header. The remaining differences are removing an extern
#   marking from the few global data tables.
# This suggests that it may not be entirely safe to unbundle this.
Provides:       bundled(openexr) = 3.2.0
# Version from the message for the commit
# e7a8d718c7c113e1c653ee31dc52421f17e09b42 that introduced pxr/external/boost/:
#
#   python: Initial import of boost::python from boost 1.85.0
#   This change just brings boost::python into the tree as a starting point for
#   the pxr_boost::python implementation. The src/ and test/ directories are
#   placed next to the public headers since we don't have separate
#   public/private directory hierarchies like boost, but the code itself is
#   unchanged and not included in the build.
#
#   We use boost 1.85.0 as the starting point even though we're currently on
#   VFX Reference Platform 2022, which specifies boost 1.76.0. This is because
#   later versions of boost are needed for other platforms and versions of
#   Python that OpenUSD supports. For example Python 3.11 requires boost
#   1.82.0+.
#
# This is not a candidate for unbundling because upstream has explicitly forked
# boost::python and modified it to work without the rest of Boost as part of an
# effort to remove the Boost dependency. While pxr_boost::python is derived
# from boost::python, it is not intended to remain compatible with it.
Provides:       bundled(boost) = 1.85.0
# From LICENSE.txt:
# ===========================================================
# PBRT (Sampling functions)
# ============================================================
# USD includes code derived from the pbrt-v4 library, retrieved from
# https://github.com/mmp/pbrt-v4/tree/8c19f304558fd7681e2fef2c395a689d0106fb05, which was
# provided subject to the unmodified Apache 2.0 license. For details, see
# https://github.com/mmp/pbrt-v4/blob/8c19f304558fd7681e2fef2c395a689d0106fb05/LICENSE.txt
#
# The bundled routines in pxr/imaging/plugin/hdEmbree/pxrPbrt/pbrtUtils.h are
# just a handful of small internal utility functions. It would not be
# reasonable to add a dependency on the full pbrt ray tracer even if these were
# exposed in a public API.
Provides:       bundled(pbrt-v4) = 4~20251208.8c19f30
# From LICENSE.txt:
# ============================================================
# Cycles (IES reader)
# ============================================================
# USD includes classes from the Blender Foundation's Cycles project, retrieved from
# https://projects.blender.org/blender/cycles/src/commit/0be21d452506ec90259b9063c28b5a6fc1cac6a1,
# which was provided subject to the unmodified Apache 2.0 license. For details, see
# https://projects.blender.org/blender/cycles/src/commit/0be21d452506ec90259b9063c28b5a6fc1cac6a1/LICENSE
#
# These are not a candidate for unbundling because they are internal utility
# functions not available in the public API. There are also some minor
# modifications for OpenUSD, documented in
# pxr/imaging/plugin/hdEmbree/pxrIES/pxr-IES.patch.
#
# Is this commit a post-release snapshot of 4.5.0, or a pre-release snapshot of
# 5.0.0? How can we tell? There doesn’t seem to be a project version number
# embedded in the source tree. Since this commit hash is only two commits ahead
# of the v4.5.0 tag, we consider it a 4.5.0 post-release.
Provides:       bundled(cycles) = 4.5.0^20251210.0be21d4

# We are currently able to unbundle these and use system libraries, but we
# retain the virtual Provides, commented out, as documentation and in case we
# ever have to switch back to the bundled versions.
#
# Version from: pxr/base/tf/pxrDoubleConversion/README
# Provides:       bundled(double-conversion) = 3.3.0
# Version from: pxr/base/tf/pxrLZ4/lz4.h (LZ4_VERSION_{MAJOR,MINOR_PATCH})
# Provides:       bundled(lz4) = 1.9.2
# Version from: pxr/base/tf/pxrCLI11/README.md
# Provides:       bundled(cli11) = 2.3.1
# Version from:
# third_party/renderman/plugin/rmanArgsParser/pugixml/pugiconfig.hpp
# (header comment)
# Provides:       bundled(pugixml) = 1.9
# Version from: pxr/base/js/rapidjson/rapidjson.h
# (RAPIDJSON_{MAJOR,MINOR,PATCH}_VERSION)
# Provides:       bundled(rapidjson) = 1.1.0
# Version from: pxr/base/tf/pxrTslRobinMap/robin_growth_policy.h
# (PXR_TSL_RH_VERSION_{MAJOR,MINOR,PATCH})
# Provides:       bundled(robin-map) = 1.3.0
# Version from pxr/imaging/plugin/hioOpenEXR/OpenEXR/deflate/libdeflate.h
# Provides:       bundled(libdeflate) = 1.18
# Version from pxr/imaging/plugin/hioAvif/AVIF/src/avif/avif.h
#   We actually have a post-release snapshot of libavif, because
#   AVIF_VERSION_DEVEL is nonzero, but it’s not easy to determine which commit
#   hash it was copied from.
# Provides:       bundled(libavif) = 1.0.1
# Version from pxr/imaging/plugin/hioAvif/AVIF/src/src-libyuv/libyuv/version.h
# LIBYUV_VERSION is a “serial number” version, e.g. 1895, that gets incremented
# every time changes are dumped into git from an internal VCS; the libyuv
# package in Fedora is considered to have version 0 and uses snapshot
# versioning. We can dig through
# https://chromium.googlesource.com/libyuv/libyuv and find the commit hash that
# corresponds to a particular serial number.
# LIBYUV_VERSION 1895 = commit a97746349b244efd54ab1eb0c0a7366717b33f39
# Provides:       bundled(libyuv) = 0^20240812.a977463
# Version from pxr/imaging/plugin/hioAvif/config/aom_version.h
# Provides:       bundled(aom) = 3.0.0

%description libs
Universal Scene Description (USD) is an efficient, scalable system for
authoring, reading, and streaming time-sampled scene description for
interchange between graphics applications.


%package        devel
Summary:        Development files for USD
Requires:       usd-libs%{?_isa} = %{version}-%{release}

# Unbundled, and exposed in the API:
Requires:       cli11-devel cli11-static
Requires:       robin-map-devel robin-map-static
# Needed by cmake config
Requires:       cmake(OpenSubdiv)
%if %{with materialx}
Requires:       cmake(materialx)
%endif

%description devel
This package contains the C++ header files and symbolic links to the shared
libraries for usd. If you would like to develop programs using usd,
you will need to install usd-devel.


# For usdview, usdcompress
%package -n python3-usd
Summary: %{summary}

BuildRequires:  pkgconfig(python3)
BuildRequires:  python3dist(jinja2)
%if %{with usdview}
BuildRequires:  desktop-file-utils
BuildRequires:  python3dist(pyside6)
BuildRequires:  pyside6-tools
BuildRequires:  python3dist(pyopengl)
%endif
Requires:       font(roboto)
Requires:       font(robotoblack)
Requires:       font(robotolight)
Requires:       font(robotomono)
Requires:       python3dist(jinja2)
%if %{with usdview}
Requires:       python3dist(pyside6)
Requires:       python3dist(pyopengl)
%endif

Requires:       usd-libs%{?_isa} = %{version}-%{release}

%py_provides    python3-pxr

%description -n python3-usd
Python language bindings for the Universal Scene Description (USD) C++ API


%prep -a
# Convert NOTICE.txt from CRNL line encoding
dos2unix NOTICE.txt

# Fix all Python shebangs recursively in .
%py3_shebang_fix .

# Further drop shebangs line for some py files
sed --regexp-extended --in-place '1{/^#!/d}' \
    pxr/usd/sdr/shaderParserTestUtils.py \
    pxr/usd/usdUtils/updateSchemaWithSdrNode.py \
    pxr/usdImaging/usdviewq/usdviewApi.py

# Unbundle Google Roboto fonts
rm --recursive --verbose pxr/usdImaging/usdviewq/fonts/*
ln --symbolic %{_datadir}/fonts/google-roboto \
    pxr/usdImaging/usdviewq/fonts/Roboto
ln --symbolic %{_datadir}/fonts/google-roboto-mono \
    pxr/usdImaging/usdviewq/fonts/Roboto_Mono

# Unbundle stb_image, stb_image_write, stb_image_resize:
pushd pxr/imaging/hio/stb
cp --preserve %{_usr}/include/stb_image.h .
patch -p1 < stb_image.patch
ln --symbolic --verbose --force %{_usr}/include/stb_image_resize.h \
    %{_usr}/include/stb_image_write.h ./
popd

# Remove bundled doxygen-awesome-css (CSS and JS files) since we are not
# building Doxygen-generated HTML documentation.
rm --recursive --verbose docs/doxygen/doxygen-awesome-css/

# Remove the bundled copy of double-conversion.
#
# From pxr/base/tf/pxrDoubleConversion/README, the upstream double-conversion
# is patched with pxr/base/tf/pxrDoubleConversion/pxr-double-conversion.patch;
# examination of that patch shows that it merely adds namespaces and renames
# symbols, rather than making functional changes, so using the system library
# should be safe.
find pxr/base/tf/pxrDoubleConversion -type f ! -name '*.h' -print -delete
for hdr in pxr/base/tf/pxrDoubleConversion/*.h
do
  cat > "${hdr}" <<EOF
#include <double-conversion/$(basename "${hdr}")>
namespace pxr_double_conversion = double_conversion;
EOF
done
# Similarly, remove the bundled copy of lz4. Change in the bundled copy can be
# identified by source-code comments, and appear to be limited to adding
# namespaces and removing C linkage.
rm --verbose pxr/base/tf/pxrLZ4/*
cat > pxr/base/tf/pxrLZ4/lz4.h <<'EOF'
#include <lz4.h>
// System LZ4 has C linkage; this just allows "using namespace"
namespace pxr_lz4 {}
EOF
# Remove the bundled copy of cli11.
rm --verbose pxr/base/tf/pxrCLI11/*
cat > pxr/base/tf/pxrCLI11/CLI11.h <<'EOF'
#include <CLI/CLI.hpp>
namespace pxr_CLI = CLI;
EOF
# Remove the bundled copy of pugixml.
find third_party/renderman/plugin/rmanArgsParser/pugixml/ \
    -type f ! -name '*.hpp' -print -delete
for hdr in third_party/renderman/plugin/rmanArgsParser/pugixml/*.hpp
do
  cat > "${hdr}" <<EOF
#include <$(basename "${hdr}")>
EOF
done
# Remove the bundled copy of rapidjson. It does not seem to have been modified
# or forked at all.
rm --recursive --verbose pxr/base/js/rapidjson/
# Remove the bundled copy of robin-map. There are several macros that are
# renamed from TSL_*/tsl_* to PXR_TSL_*/pxr_tsl_* in the bundled copy, and we
# could “alias” these if necessary to avoid patching call sites, but for now
# are not used outside the library headers and we can get by with merely
# aliasing the namespace.
find pxr/base/tf/pxrTslRobinMap -type f ! -name '*.h' -print -delete
for hdr in pxr/base/tf/pxrTslRobinMap/*.h
do
  cat > "${hdr}" <<EOF
#include <tsl/$(basename "${hdr}")>
namespace pxr_tsl = tsl;
EOF
done
# Remove the bundled copy of libdeflate.
rm --recursive --verbose pxr/imaging/plugin/hioOpenEXR/OpenEXR/deflate/
# Remove the bundled copies of libavif, along with the associated libaom and
# the libyuv that is in the libavif sources.
rm --recursive --verbose pxr/imaging/plugin/hioAvif/aom/ \
    pxr/imaging/plugin/hioAvif/AVIF/

# Use c++17 standard otherwise build fails
sed --in-place 's|set(CMAKE_CXX_STANDARD 14)|set(CMAKE_CXX_STANDARD 17)|g' \
        cmake/defaults/CXXDefaults.cmake

# Fix libdir installation
sed --in-place 's|lib/usd|%{_libdir}/usd|g' \
        cmake/macros/{Private,Public}.cmake
sed --in-place 's|plugin/usd|%{_libdir}/usd/plugin|g' \
        cmake/macros/{Private,Public}.cmake
sed --in-place 's|"lib"|%{_libdir}|g' \
        cmake/macros/{Private,Public}.cmake
sed --in-place 's|/python|/python%{python3_version}/site-packages|g' \
        cmake/macros/{Private,Public}.cmake \
        pxr/usdImaging/usdviewq/CMakeLists.txt
sed --in-place 's|/pxrConfig.cmake|%{_libdir}/cmake/pxr/pxrConfig.cmake|g' \
        pxr/CMakeLists.txt
sed --in-place 's|"cmake"|"%{_libdir}/cmake/pxr"|g' \
        pxr/CMakeLists.txt
sed --in-place 's|${PXR_CMAKE_DIR}/cmake|${PXR_CMAKE_DIR}|g' \
        pxr/pxrConfig.cmake.in
sed --in-place 's|${PXR_CMAKE_DIR}/include|/usr/include|g' \
        pxr/pxrConfig.cmake.in
sed --in-place 's|EXACT COMPONENTS|COMPONENTS|g' \
        pxr/pxrConfig.cmake.in

# Fix cmake directory destination
sed --in-place 's|"${CMAKE_INSTALL_PREFIX}"|%{_libdir}/cmake/pxr|g' \
    pxr/CMakeLists.txt

# Use Embree4 instead of Embree3. The find-then-modify pattern preserves mtimes
# on sources that did not need to be modified.
find . -type f -exec gawk '/embree3/ { print FILENAME }' '{}' '+' |
  xargs --no-run-if-empty sed --regexp-extended --in-place 's/(embree)3/\14/'


%conf -p
# The necessary include path for Imath is not set everywhere it’s needed. It’s
# not immediately clear exactly why this is happening here or what should be
# changed upstream.
extra_flags="${extra_flags-} $(pkgconf --cflags Imath)"

# Suppress deprecation warnings from TBB; upstream should act on them
# eventually, but they just add noise here.
extra_flags="${extra_flags-} -DTBB_SUPPRESS_DEPRECATED_MESSAGES=1"


%install -a
# Fix python3 files installation
mkdir --parents %{buildroot}%{python3_sitearch}
mv %{buildroot}%{python3_sitelib}/* %{buildroot}%{python3_sitearch}

# Upstream may expect to use this as a script in development, but we install it
# without executable permissions, so we remove the shebang.
sed --regexp-extended --in-place '1{/^#!/d}' \
    '%{buildroot}%{python3_sitearch}/pxr/Usd/usdGenSchema.py'

%if %{with usdview}
# Install a desktop icon for usdview
desktop-file-install                                    \
--dir=%{buildroot}%{_datadir}/applications              \
%{SOURCE1}
%endif

# Little hack until this issue is resolved
# https://github.com/PixarAnimationStudios/OpenUSD/issues/3310
sed --in-place 's|OpenGL::GL|${OPENGL_gl_LIBRARY}|g' \
        %{buildroot}%{_libdir}/cmake/pxr/pxrTargets.cmake

# Generate and install man pages. While generating the man pages might more
# properly go in %%build, it is generally much easier to do this here in a
# single step, using the entry points installed into the buildroot. This is
# especially true for the entry points that are Python scripts.
install --directory '%{buildroot}%{_mandir}/man1'
for cmd in %{buildroot}%{_bindir}/*
do
  PYTHONPATH='%{buildroot}%{python3_sitearch}' \
      LD_LIBRARY_PATH='%{buildroot}%{_libdir}' \
      help2man \
      --no-info --no-discard-stderr --version-string='%{version}' \
      --output="%{buildroot}%{_mandir}/man1/$(basename "${cmd}").1" \
      "${cmd}"
done


%check -p
%if %{with usdview}
desktop-file-validate \
    '%{buildroot}%{_datadir}/applications/org.openusd.usdview.desktop'
%endif


%files
%doc NOTICE.txt README.md

%{_bindir}/hdGenSchema
%{_bindir}/sdfdump
%{_bindir}/sdffilter
%if %{with materialx}
%{_bindir}/usdBakeMaterialX
%endif
%{_bindir}/usdGenSchema
%{_bindir}/usdInitSchema
%{_bindir}/usdcat
%{_bindir}/usdchecker
%if %{with draco}
%{_bindir}/usdcompress
%endif
%{_bindir}/usddiff
%{_bindir}/usddumpcrate
%{_bindir}/usdedit
%{_bindir}/usdfixbrokenpixarschemas
%{_bindir}/usdgenschemafromsdr
%{_bindir}/usdmeasureperformance
%{_bindir}/usdrecord
%{_bindir}/usdresolve
%{_bindir}/usdstitch
%{_bindir}/usdstitchclips
%{_bindir}/usdtree
%{_bindir}/usdupdatecrate
%{_bindir}/usdzip
%if %{with usdview}
%{_datadir}/applications/org.openusd.usdview.desktop
%{_bindir}/testusdview
%{_bindir}/usdview
%endif

%{_mandir}/man1/hdGenSchema.1*
%{_mandir}/man1/sdfdump.1*
%{_mandir}/man1/sdffilter.1*
%if %{with materialx}
%{_mandir}/man1/usdBakeMaterialX.1*
%endif
%{_mandir}/man1/usdGenSchema.1*
%{_mandir}/man1/usdInitSchema.1*
%{_mandir}/man1/usdcat.1*
%{_mandir}/man1/usdchecker.1*
%if %{with draco}
%{_mandir}/man1/usdcompress.1*
%endif
%{_mandir}/man1/usddiff.1*
%{_mandir}/man1/usddumpcrate.1*
%{_mandir}/man1/usdedit.1*
%{_mandir}/man1/usdfixbrokenpixarschemas.1*
%{_mandir}/man1/usdgenschemafromsdr.1*
%{_mandir}/man1/usdmeasureperformance.1*
%{_mandir}/man1/usdrecord.1*
%{_mandir}/man1/usdresolve.1*
%{_mandir}/man1/usdstitch.1*
%{_mandir}/man1/usdstitchclips.1*
%{_mandir}/man1/usdtree.1*
%{_mandir}/man1/usdupdatecrate.1*
%{_mandir}/man1/usdzip.1*
%if %{with usdview}
%{_mandir}/man1/testusdview.1*
%{_mandir}/man1/usdview.1*
%endif


%files -n python3-usd
%{python3_sitearch}/pxr/


%files libs
%license LICENSE.txt
%doc NOTICE.txt README.md
%{_libdir}/libusd_ms.so.%{downstream_so_version}
# While headers normally go in -devel packages, those in
# %%{_libdir}/usd/usd/resources/codegenTemplates/ are used as data (templates
# for generated code), and it makes sense to package them with the rest of the
# library resources. (Technically, these are currently used only by the
# usdGenSchema command-line tool, so they could be moved to the base package,
# but this is probably too fussy.)
%{_libdir}/usd/


%files devel
%doc BUILDING.md CHANGELOG.md VERSIONS.md
%{_includedir}/pxr/
%{_libdir}/libusd_ms.so
%{_libdir}/cmake/pxr/pxrConfig.cmake
%{_libdir}/cmake/pxr/pxrTargets.cmake
%{_libdir}/cmake/pxr/pxrTargets-release.cmake


%changelog
%autochangelog
