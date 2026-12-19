%bcond  qt6     1

%dnl %global llvm_compat __

#global commit xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
#global snapdate YYYYMMDD

Name:           openshadinglanguage
Version:        1.16.2.0%{?commit:~%{snapdate}git%{sub %{commit} 1 7}}
# This is based on the first two components of the version, so we could produce
# it automatically, but we rewrite it manually here as a reminder, to reduce
# the likelihood of undetected SONAME version bumps.
%global so_version 1.16
Release:        %autorelease
Summary:        Advanced shading language for production GI renderers

# The primary overall license is BSD-3-Clause, but from THIRD-PARTY.md
#   Many bits of code flow back and forth between OIIO and OSL, especially
#   parts of the CMake build system.
# Anything with SPDX-License-Identifier: BSD-3-Clause in its header comment
# must therefore be presumed to be *possibly* (BSD-3-Clause AND Apache-2.0).
#
# The entire source is therefore BSD-3-Clause AND Apache-2.0, except:
#
# BSD-3-Clause (only):
#   - Some files surely lack Apache-2.0 content, but it is not possible to make
#     a complete list of such files. A few files have headers with
#     “SPDX-License-Identifier: BSD-3-Clause” and are therefore definitively
#     BSD-3-Clause (only); we don’t attempt to find and list all such files.
# BSD-3-Clause AND LicenseRef-Fedora-Public-Domain (see THIRD-PARTY.md):
#   - src/include/OSL/oslnoise.h
# CC-BY-4.0 (in general, all documentation; only some are installed):
#   - INSTALL.md
#   - GOVERNANCE.md
#   - CONTRIBUTING.md
#   - CHANGES.md
#   - ASWF/meetings/template.md
#   - ASWF/meetings/2020-04-02.md
#   - docs/build_install/README.md
#   - docs/build_install/windows/Readme.md
#   - docs/app_integration/OptiX-Inlining-Options.md
#   - docs/dev/{RELEASING,CodeReview,Build_Profiling}.md, and probably the
#     other files in this directory, although they lack SPDX headers
#   - src/doc/, everything except:
#     BSD-3-Clause:
#       * src/doc/{cliff.toml,CMakeLists.txt,Makefile}
#     BSD-3-Clause AND CC-BY-4.0:
#       * src/doc/intro.md
#
# Additionally, the following dependency is a header-only library, so we must
# treat it as a static library, and its license contributes to the licenses of
# the binary RPMs.
#
# MIT:
#   - robin-map
License:        %{shrink:
                BSD-3-Clause AND
                Apache-2.0 AND
                LicenseRef-Fedora-Public-Domain AND
                CC-BY-4.0 AND
                MIT
                }
# Additionally, the following are under other acceptable licenses but are
# removed in %%prep and not packaged in any binary RPM:
#
# Pixar (https://github.com/spdx/license-list-XML/issues/2225):
#   - docs/build_install/windows/build_osl.py
# BSD-2-Clause
#  - src/doc/markdeep.min.js
# BSD-2-Clause OR LicenseRef-Fedora-Public-Domain:
#   - src/doc/docs.css
SourceLicense:  %{shrink:
                %{license} AND
                Pixar AND
                BSD-2-Clause AND
                (BSD-2-Clause OR LicenseRef-Fedora-Public-Domain)
                }
URL:            https://github.com/AcademySoftwareFoundation/OpenShadingLanguage
%if %{undefined commit}
Source:         %{url}/archive/v%{version}/OpenShadingLanguage-%{version}.tar.gz
%else
Source:         %{url}/archive/%{commit}/OpenShadingLanguage-%{commit}.tar.gz
%endif

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

BuildRequires:  bison >= 2.7
BuildRequires:  clang%{?llvm_compat}-devel
BuildRequires:  cmake >= 3.23
BuildRequires:  flex >= 2.5.35
BuildRequires:  gcc
BuildRequires:  gcc-c++ >= 9.3
BuildRequires:  help2man
BuildRequires:  llvm%{?llvm_compat}-devel >= 14
# Needed for OSL pointcloud functions
BuildRequires:  partio-devel
BuildRequires:  cmake(Imath) >= 3.1
BuildRequires:  cmake(OpenImageIO) >= 3.0
# Query the installed OIIO version for its plugin directory in %%install.
BuildRequires:  pkgconfig(OpenImageIO) >= 3.0
BuildRequires:  pkgconfig(pugixml) >= 1.8
BuildRequires:  pkgconfig(zlib)
# -static required by policy for a header-only library
BuildRequires:  robin-map-static

# For osltoy
%if %{with qt6}
BuildRequires:  pkgconfig(Qt6Widgets) >= 6.0
%endif

# 64 bit only
ExcludeArch:    %{ix86} %{arm}

# HTML documentation removed due to necessary pre-minified JavaScript:
Obsoletes:      %{name}-doc < 1.12.13.0-6

%global common_description %{expand:
Open Shading Language (OSL) is a small but rich language for programmable
shading in advanced renderers and other applications, ideal for describing
materials, lights, displacement, and pattern generation.}

%description %{common_description}

%package example-shaders-source
Summary:        OSL shader examples

# See the comment above the base package’s License field. This subpackage
# doesn’t contain and isn’t derived from anything enumerated there as falling
# outside the “overall” license.
License:        BSD-3-Clause AND Apache-2.0

BuildArch:      noarch

Requires:       %{name} = %{version}-%{release}
Requires:       %{name}-common-headers = %{version}-%{release}

%description example-shaders-source %{common_description}

This package contains some OSL example shaders.

%package common-headers
Summary:        OSL standard library and auxiliary headers

# See the comment above the base package’s License field. This subpackage
# doesn’t contain and isn’t derived from anything enumerated there as falling
# outside the “overall” license.
License:        BSD-3-Clause AND Apache-2.0
BuildArch:      noarch

%description common-headers %{common_description}

This package contains the OSL standard library headers, as well
as some additional headers useful for writing shaders.

%package -n OpenImageIO-plugin-osl
Summary:        OpenImageIO input plugin

# See the comment above the base package’s License field. This subpackage
# doesn’t contain and isn’t derived from anything enumerated there as falling
# outside the “overall” license. Headers are only from shaders/, and don’t
# include src/include/OSL/oslnoise.h.
License:        BSD-3-Clause AND Apache-2.0
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description -n OpenImageIO-plugin-osl %{common_description}

This is a plugin to access OSL from OpenImageIO.

%package        libs
Summary:        OpenShadingLanguage's libraries
# The shader compiler library needs stdosl.h, including in consumers such as Blender.
Requires:       %{name}-common-headers = %{version}-%{release}

%description    libs %{common_description}

%package        devel
Summary:        Development files for %{name}

# See the comment above the base package’s License field. This subpackage
# doesn’t contain documentation, so nothing is CC-BY-4.0.
License:        BSD-3-Clause AND Apache-2.0 AND LicenseRef-Fedora-Public-Domain
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
# Exported CMake targets reference tools (including oslc) in the main package.
Requires:       %{name}%{?_isa} = %{version}-%{release}
# Public OSL headers expose OpenImageIO and Imath types.
Requires:       OpenImageIO-devel%{?_isa}
Requires:       imath-devel%{?_isa}

%description    devel %{common_description}

The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%package        -n python3-%{name}
Summary:        %{summary}

# See the comment above the base package’s License field. This subpackage
# doesn’t contain documentation, so nothing is CC-BY-4.0.
License:        BSD-3-Clause AND Apache-2.0 AND LicenseRef-Fedora-Public-Domain
# Keep both backends available for upstream's OpenImageIO-dependent auto selection.
# OpenImageIO 3.2+ defaults to nanobind; older versions default to pybind11.
BuildRequires:  cmake(pybind11) >= 2.7
BuildRequires:  python3-devel
BuildRequires:  python3dist(nanobind) >= 2.8
BuildRequires:  python3dist(numpy)
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description    -n python3-%{name} %{common_description}

%prep
%if %{undefined commit}
%autosetup -p1 -n OpenShadingLanguage-%{version}
%else
%autosetup -p1 -n OpenShadingLanguage-%{commit}
%endif

# Use python3 binary instead of unversioned python
find . -name CMakeLists.txt -type f -exec sed -i -E 's/(COMMAND[[:space:]]+)python\b/\1python3/g' {} +

# Fix all Python shebangs recursively in .
%py3_shebang_fix .

# Remove files that are under licenses that are acceptable in Fedora, but which
# we haven’t included in any License field, so we want to make sure that the
# files bearing them aren’t installed.
#
# Pixar (https://github.com/spdx/license-list-XML/issues/2225):
rm -fv docs/build_install/windows/build_osl.py
# BSD-2-Clause
rm -fv src/doc/markdeep.min.js
# BSD-2-Clause OR LicenseRef-Fedora-Public-Domain:
rm -fv src/doc/docs.css

# Make sure we didn’t miss any bundled and pre-minified JavaScript
# https://docs.fedoraproject.org/en-US/packaging-guidelines/JavaScript/#_compilationminification
find . -type f -name '*.min.js' -print -delete

%build
%cmake \
   -DCMAKE_CXX_STANDARD=17 \
   -DCMAKE_INSTALL_DOCDIR:PATH=%{_docdir}/%{name} \
   -DCMAKE_SKIP_RPATH=TRUE \
   -DUSE_QT:BOOL=%{with qt6} \
   -DLLVM_STATIC=0 \
   -DLLVM_CONFIG=$(command -v llvm-config%{?llvm_compat:-%{llvm_compat}}) \
   -DOSL_SHADER_INSTALL_DIR:PATH=%{_datadir}/%{name}/shaders/ \
   -Dpartio_DIR=%{_prefix} \
   -DPARTIO_INCLUDE_DIR=%{_includedir} \
   -DPARTIO_LIBRARIES=%{_libdir}/libpartio.so \
   -DPYTHON_VERSION=%{python3_version} \
   -DSTOP_ON_WARNING=OFF \
   -DINSTALL_DOCS=OFF
%cmake_build

mkdir -p %{_vpath_builddir}/man/man1
commands=(oslc oslinfo testrender testshade testshade_dso)
%if %{with qt6}
commands+=(osltoy)
%endif
for cmd in "${commands[@]}"
do
  cmdpath="%{_vpath_builddir}/bin/${cmd}"
  summary="$(
    LD_LIBRARY_PATH='%{_vpath_builddir}/lib' "${cmdpath}" --help |
    head -n 1 |
    sed -r 's/.* -- //'
  )"
  LD_LIBRARY_PATH='%{_vpath_builddir}/lib' help2man \
      --no-info \
      --version-string='%{version}' \
      --name="${summary}" \
      --output="%{_vpath_builddir}/man/man1/${cmd}.1" \
      "${cmdpath}"
done

%install
%cmake_install

# Determine the default plugin search path only after BuildRequires are installed.
# See https://github.com/OpenImageIO/oiio/issues/2583
oiio_version=$(pkg-config --modversion OpenImageIO)
oiio_major_minor_ver=$(echo "$oiio_version" | cut -d . -f 1-2)
oiio_plugin_dir="OpenImageIO-${oiio_major_minor_ver}"

mkdir -p "%{buildroot}%{_libdir}/${oiio_plugin_dir}"
mv "%{buildroot}%{_libdir}/osl.imageio.so" \
    "%{buildroot}%{_libdir}/${oiio_plugin_dir}/"
# Retain the compatibility symlink with a relative target.
ln -s "${oiio_plugin_dir}/osl.imageio.so" \
    "%{buildroot}%{_libdir}/osl.imageio.so"

# Install manual files
install -t '%{buildroot}%{_mandir}/man1' -D -p -m 0644 \
    %{_vpath_builddir}/man/man1/*.1

# Remove unneeded files
rm -fr %{buildroot}%{_prefix}/build-scripts
rm -fr %{buildroot}%{_prefix}/cmake/llvm_macros.cmake

%files
%doc CHANGES.md README.md
%{_bindir}/oslc
%{_bindir}/oslinfo
%if %{with qt6}
%{_bindir}/osltoy
%endif
%{_bindir}/testrender
%{_bindir}/testshade
%{_bindir}/testshade_dso

%{_mandir}/man1/oslc.1*
%{_mandir}/man1/oslinfo.1*
%if %{with qt6}
%{_mandir}/man1/osltoy.1*
%endif
%{_mandir}/man1/testrender.1*
%{_mandir}/man1/testshade.1*
%{_mandir}/man1/testshade_dso.1*

%files example-shaders-source
%{_datadir}/%{name}/shaders/*.osl
%{_datadir}/%{name}/shaders/*.oso

%files common-headers
%license LICENSE.md THIRD-PARTY.md
%dir %{_datadir}/%{name}
%dir %{_datadir}/%{name}/shaders
%{_datadir}/%{name}/shaders/*.h

%files -n OpenImageIO-plugin-osl
%license LICENSE.md
%dir %{_libdir}/OpenImageIO-*/
%{_libdir}/OpenImageIO-*/osl.imageio.so
%{_libdir}/osl.imageio.so

%files libs
%license LICENSE.md THIRD-PARTY.md
%doc CHANGES.md README.md
%{_libdir}/libosl*.so.%{so_version}{,.*}
%{_libdir}/libtestshade.so.%{so_version}{,.*}

%files devel
%{_includedir}/OSL/
%{_libdir}/libosl*.so
%{_libdir}/libtestshade.so
%{_libdir}/cmake/OSL/
%{_libdir}/pkgconfig/osl*.pc

%files -n python3-%{name}
%{python3_sitearch}/oslquery/

%changelog
%autochangelog
