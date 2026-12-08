# Conditional build options (1=enabled by default)
%bcond          openimageio 1  # OIIO plugin support
%bcond          python      1  # Python bindings
%bcond          viewer      0  # Graphical viewer

%if %{with python}
%global materialx_python_dir %{python3_sitearch}/MaterialX
%endif

Name:           materialx
Version:        1.39.6
Release:        %autorelease
Summary:        Vendor-neutral specification for 3D material interchange

License:        %{shrink:
                Apache-2.0 AND
                BSD-3-Clause AND
                BSL-1.0 AND
                CC0-1.0 AND
                ISC AND
                MIT AND
                MIT-Khronos-old AND
                Zlib
                }
# All files under Apache 2.0 License expect the following
# MIT
# source/MaterialXRender/External/Cgltf/cgltf.h
# BSD-3-Clause
# libraries/stdlib/genglsl/lib/
# libraries/stdlib/genosl/include
# source/PyMaterialX/External/PyBind11/tools/FindPythonLibsNew.cmake
# BSL-1.0
# source/MaterialXTest/External/Catch/catch.hpp
# MIT-Khronos-old
# source/MaterialXRenderGlsl/External/Glad/khrplatform.h
# MIT
# documents/DoxygenAwesome/
# source/MaterialXFormat/External/PugiXML
# source/MaterialXRender/External/TinyObjLoader/tiny_obj_loader.h
# source/MaterialXRender/External/StbImage/stb_image.h
# source/MaterialXRender/External/StbImage/stb_image_write.h
# Zlib
# source/MaterialXGraphEditor/External/Glfw/src/mappings.h
# source/MaterialXGraphEditor/External/Glfw/src/mappings.h.in

URL:            https://materialx.org/
Source0:        https://github.com/AcademySoftwareFoundation/MaterialX/releases/download/v%{version}/MaterialX-%{version}.tar.gz

# Use GNUInstallDirs for proper Fedora filesystem layout
Patch0:         materialx-gnuinstalldirs.patch
# Fix configure_file writing to install prefix during configure phase
Patch1:         materialx-fix-python-setup-configure.patch
# Fix installation paths - remove doc install (handled by RPM macros) and
# fix incorrect MDL installation to absolute build path
Patch2:         materialx-fix-install-paths.patch

#========================================
# Build Requirements
#========================================

# Core toolchain
BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  pkgconfig

# Graphics dependencies
BuildRequires:  openshadinglanguage
BuildRequires:  pkgconfig(catch2)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(glfw3)
BuildRequires:  pkgconfig(oslcomp)
BuildRequires:  pkgconfig(wayland-client) >= 0.2.7
BuildRequires:  pkgconfig(wayland-protocols) >= 1.15
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xrandr)
BuildRequires:  pkgconfig(xcursor)
BuildRequires:  pkgconfig(xi)
BuildRequires:  pkgconfig(xt)
# Optional components
%if %{with openimageio}
BuildRequires:  OpenImageIO-plugin-osl
BuildRequires:  pkgconfig(OpenImageIO)
%endif

# Viewer needs access to upstream git submodule
%if %{with viewer}
BuildRequires:  desktop-file-utils
BuildRequires:  hicolor-icon-theme
%endif

# Only 64-bits architectures supported
ExcludeArch: %{ix86} %{arm}

#========================================
# Package Definitions
#========================================

%description
Physically-based material interchange specification for 3D rendering workflows.

%package data
Summary:        MaterialX examples and resources
License:        Apache-2.0
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}

%description data
Examples and resources for MaterialX.

%package devel
Summary:        Development files for MaterialX
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       %{name}-data = %{version}-%{release}

%description devel
Development files for building applications using MaterialX.

%if %{with python}
%package -n python3-%{name}
Summary:        Python 3 bindings for MaterialX
BuildRequires:  help2man
BuildRequires:  python3-devel
BuildRequires:  pkgconfig(pybind11)
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       %{name}-data = %{version}-%{release}

%description -n python3-%{name}
Python bindings for MaterialX material standard.
%endif

%if %{with viewer}
%package viewer
Summary:        MaterialX graphical viewer
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description viewer
Interactive viewer for MaterialX materials.
%endif

#========================================
# Build Preparation
#========================================

%prep
%autosetup -p1 -n MaterialX-%{version}

# Remove bundled assets
find . -type f \( -name '*.tt[cf]' -o -name '*.ot[cf]' -o -name '*.woff*' \) -delete

# Export Fedora data paths, including the upstream 1.39.6 stdlib placeholder.
sed -i \
    -e 's|@PACKAGE_CMAKE_INSTALL_PREFIX@/@MATERIALX_INSTALL_STDLIB_PATH@|%{_datadir}/%{name}/libraries|' \
    -e 's|@PACKAGE_CMAKE_INSTALL_PREFIX@/libraries|%{_datadir}/%{name}/libraries|' \
    -e 's|@PACKAGE_CMAKE_INSTALL_PREFIX@/resources|%{_datadir}/%{name}/resources|' \
    cmake/modules/MaterialXConfig.cmake.in

%if %{with python}
# Python bindings are a separate RPM, not a prerequisite for C++ consumers.
# https://bugzilla.redhat.com/show_bug.cgi?id=2441663
sed -i \
    -e 's|@PACKAGE_CMAKE_INSTALL_PREFIX@/python|%{materialx_python_dir}|' \
    -e 's/set_and_check(MATERIALX_PYTHON_DIR/set(MATERIALX_PYTHON_DIR/' \
    cmake/modules/MaterialXConfig.cmake.in
%py3_shebang_fix python/Scripts
# These are importable modules, not executable scripts.
sed -i '1{/^#!/d;}' python/MaterialX/{datatype,main}.py
%endif

#========================================
# Build Configuration
#========================================

%build
%cmake \
    -DCMAKE_BUILD_TYPE=RelWithDebInfo \
    -DCMAKE_SKIP_INSTALL_RPATH=ON \
    -DCMAKE_INSTALL_LIBDIR=%{_libdir} \
    -DMATERIALX_BUILD_SHARED_LIBS=ON \
    -DMATERIALX_BUILD_TESTS=ON \
%if %{with openimageio}
    -DMATERIALX_BUILD_OIIO=ON \
%else
    -DMATERIALX_BUILD_OIIO=OFF \
%endif
%if %{with viewer}
    -DMATERIALX_BUILD_VIEWER=ON \
    -DMATERIALX_BUILD_GRAPH_EDITOR=ON \
%endif
%if %{with python}
    -DMATERIALX_BUILD_PYTHON=ON \
    -DMATERIALX_PYTHON_EXECUTABLE=%{__python3} \
    -DPYBIND11_FINDPYTHON=ON \
    -DPython_EXECUTABLE=%{__python3} \
%else
    -DMATERIALX_BUILD_PYTHON=OFF \
%endif

%cmake_build

#========================================
# Installation
#========================================

%install
%cmake_install

# Upstream left an empty header at the former shader generator location.
# Preserve compatibility for consumers including the old path.
old_header=%{buildroot}%{_includedir}/MaterialXGenShader/HwShaderGenerator.h
test -s %{buildroot}%{_includedir}/MaterialXGenHw/HwShaderGenerator.h
if [ -f "$old_header" ] && [ ! -s "$old_header" ]; then
    printf '#pragma once\n#include <MaterialXGenHw/HwShaderGenerator.h>\n' > "$old_header"
fi

%if %{with python}
# Move the complete upstream Python package (including extension modules).
install -d %{buildroot}%{python3_sitearch} %{buildroot}%{_bindir}
mv %{buildroot}%{_prefix}/python/MaterialX %{buildroot}%{materialx_python_dir}
# Preserve the historical Fedora lowercase import name.
ln -s MaterialX %{buildroot}%{python3_sitearch}/%{name}
# Share the standard library with the data subpackage instead of duplicating it.
python_data=%{buildroot}%{materialx_python_dir}/share/%{name}
system_data=%{buildroot}%{_datadir}/%{name}
# Only replace the duplicate library tree after verifying identical contents.
# The system tree may contain additional files.
while IFS= read -r -d '' file; do
    cmp "$file" "$system_data/libraries/${file#"$python_data/libraries/"}"
done < <(find "$python_data/libraries" -type f -print0)
rm -r "$python_data/libraries"
ln -s "$(realpath --relative-to="$python_data" "$system_data/libraries")" "$python_data/libraries"

for file in %{buildroot}%{_prefix}/python/Scripts/*.py; do
    # OIIO loader is a sample with additional optional Python dependencies.
    [ "$(basename "$file")" != oiio_loader.py ] || continue
    install -pm755 "$file" "%{buildroot}%{_bindir}/$(basename "$file" .py)"
done
rm -r %{buildroot}%{_prefix}/python
%endif


# Package the library README only in the standard documentation directory.
cmp libraries/README.md %{buildroot}%{_datadir}/%{name}/libraries/README.md
rm %{buildroot}%{_datadir}/%{name}/libraries/README.md

# License documentation
install -Dpm644 LICENSE -t %{buildroot}%{_licensedir}/%{name}/
# Boost Software License 1.0
install -Dpm644 source/MaterialXTest/External/Catch/LICENSE.txt \
    licensepack/BSL-license
# MIT-Khronos-old License
install -Dpm644 source/MaterialXRenderGlsl/External/Glad/LICENSE \
    licensepack/MIT-Khronos-old-license
# BSD 3-Clause License
install -Dpm644 source/PyMaterialX/External/PyBind11/LICENSE \
    licensepack/BSD-license
# MIT License
install -Dpm644 source/MaterialXRender/External/Cgltf/LICENSE \
    licensepack/MIT-license


%if %{with viewer}
# Desktop integration
install -Dpm644 documents/Images/MaterialXLogo_200x155.png \
    %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/%{name}.png

# Generate desktop files
for app in viewer graph-editor; do
  desktop-file-install --dir=%{buildroot}%{_datadir}/applications \
    --add-category Graphics \
    --add-category 3DGraphics \
    --set-key Name --set-value "MaterialX ${app%-*}" \
    --set-key Exec --set-value "MaterialX${app//-}" \
    --set-key Icon --set-value "%{name}" \
    --set-key Comment --set-value "MaterialX ${app%-*}" \
    %{name}-${app}.desktop
done
%endif

# Generate manual pages for the Python command-line tools only.
%if %{with python}
install -d %{buildroot}%{_mandir}/man1
for cmd in baketextures creatematerial generateshader genmdl mxdoc mxformat mxspec mxvalidate pybind_docs translateshader writenodegraphs; do
    LD_LIBRARY_PATH=%{buildroot}%{_libdir} \
    PYTHONPATH=%{buildroot}%{python3_sitearch} \
        help2man --no-info --no-discard-stderr --version-string='%{version}' \
        --output="%{buildroot}%{_mandir}/man1/${cmd}.1" \
        "%{buildroot}%{_bindir}/${cmd}"
done
%endif

#========================================
# Test
#========================================
%check
# Exclude tests that require a display (GLSL) or have OSL rendering issues in mock environment
%ctest -- -E "Render_GLSL_TestSuite|GenReference_OSL_Reference|Render_OSL_TestSuite"

%if %{with python}
# Verify the staged extension modules and the public upstream import name.
LD_LIBRARY_PATH=%{buildroot}%{_libdir} \
PYTHONPATH=%{buildroot}%{python3_sitearch} \
    %{__python3} -c 'import MaterialX as mx; assert mx.getVersionString() == "%{version}"; assert mx.createDocument() is not None'

# Verify the shared Python standard library path resolves inside the buildroot.
test -f %{buildroot}%{materialx_python_dir}/share/%{name}/libraries/stdlib/stdlib_defs.mtlx

# The exported configuration must not require the optional Python directory.
config=%{buildroot}%{_libdir}/cmake/MaterialX/MaterialXConfig.cmake
grep -F 'set(MATERIALX_PYTHON_DIR "%{materialx_python_dir}")' "$config"
if grep -q 'set_and_check(MATERIALX_PYTHON_DIR' "$config"; then
    exit 1
fi
%endif

#========================================
# File Manifest
#========================================

%files
%license LICENSE licensepack/*
%doc README.md CHANGELOG.md THIRD-PARTY.md
%{_libdir}/libMaterialX*.so.{1,%{version}}

%files data
%doc libraries/README.md
%{_datadir}/%{name}/

%files devel
%doc README.md
%{_includedir}/MaterialX*
%{_libdir}/libMaterialX*.so
%{_libdir}/cmake/MaterialX/

%if %{with python}
%files -n python3-%{name}
%doc python/Scripts/oiio_loader.py
%{materialx_python_dir}/
%{python3_sitearch}/%{name}
%{_bindir}/baketextures
%{_bindir}/creatematerial
%{_bindir}/generateshader
%{_bindir}/genmdl
%{_bindir}/mxdoc
%{_bindir}/mxformat
%{_bindir}/mxspec
%{_bindir}/mxvalidate
%{_bindir}/pybind_docs
%{_bindir}/translateshader
%{_bindir}/writenodegraphs
%{_mandir}/man1/baketextures.1*
%{_mandir}/man1/creatematerial.1*
%{_mandir}/man1/generateshader.1*
%{_mandir}/man1/genmdl.1*
%{_mandir}/man1/mxdoc.1*
%{_mandir}/man1/mxformat.1*
%{_mandir}/man1/mxspec.1*
%{_mandir}/man1/mxvalidate.1*
%{_mandir}/man1/pybind_docs.1*
%{_mandir}/man1/translateshader.1*
%{_mandir}/man1/writenodegraphs.1*
%endif

%if %{with viewer}
%files viewer
%{_bindir}/MaterialX{View,GraphEditor}
%{_datadir}/icons/hicolor/*/apps/%{name}.png
%{_datadir}/applications/%{name}-{graph-editor,viewer}.desktop
%endif

%changelog
%autochangelog


