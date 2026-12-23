%global so_version 1

%global _vpath_builddir %{_vendor}-%{_target_os}-build-${binding}

Name:       onnx
Version:    1.23.2
Release:    %autorelease
Summary:    Open standard for machine learning interoperability
License:    Apache-2.0

URL:        https://github.com/onnx/onnx
Source0:    https://github.com/onnx/onnx/archive/v%{version}/%{name}-%{version}.tar.gz
# Build shared libraries and fix install location 
Patch:      0001-Add-version-to-shared-library.patch

%if %{undefined fc40} && %{undefined fc41}
# https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}
%endif

BuildRequires:  cmake >= 3.13
BuildRequires:  make
BuildRequires:  findutils
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  zlib-devel
BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  python3-pybind11
BuildRequires:  python3-pytest
BuildRequires:  python3-nanobind
BuildRequires:  python3-ml-dtypes 
BuildRequires:  python3-protobuf
BuildRequires:  python3-pillow
BuildRequires:  protobuf-devel

%global _description %{expand:
%{name} provides an open source format for AI models, both deep learning and
traditional ML. It defines an extensible computation graph model, as well as
definitions of built-in operators and standard data types.}

%description %_description

Obsoletes:      %{name}-libs < %{version}-%{release}
Provides:       %{name}-libs = %{version}-%{release}
Provides:       %{name}-libs%{?_isa} = %{version}-%{release}

%package static
Summary:        Static libraries for %{name}
Requires:       %{name}-devel%{?_isa} = %{version}-%{release}

%description static %_description

%package devel
Summary:    Development files for %{name}
Requires:   %{name} = %{version}-%{release}

%description devel %_description

%package -n python3-onnx
Summary:    %{summary}
Requires:   %{name} = %{version}-%{release}

%description -n python3-onnx %_description

%prep
%autosetup -p1 -n onnx-%{version}
%pyproject_patch_dependency protobuf:drop_constraints

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_verify_license

# Remove unnecesary symbols on static build
cp CMakeLists.txt CMakeLists.txt.bak
sed -i 's/add_library(onnx $<TARGET_OBJECTS:onnx_proto>)/add_library(onnx)\ntarget_link_libraries(onnx PUBLIC onnx_proto)/' CMakeLists.txt

binding=static
%cmake \
    -DBUILD_SHARED_LIBS=OFF \
    -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
    -DONNX_USE_LITE_PROTO=OFF \
    -DONNX_USE_PROTOBUF_SHARED_LIBS=ON \
    -DONNX_BUILD_PYTHON=OFF \
    -DCMAKE_SKIP_RPATH:BOOL=ON \
    -DONNX_DISABLE_STATIC_REGISTRATION=ON
%cmake_build

mv -f CMakeLists.txt.bak CMakeLists.txt

binding=shared
%cmake \
    -DBUILD_SHARED_LIBS=ON \
    -DONNX_USE_LITE_PROTO=OFF \
    -DONNX_USE_PROTOBUF_SHARED_LIBS=ON \
    -DONNX_BUILD_PYTHON=OFF \
    -DCMAKE_SKIP_RPATH:BOOL=ON
%cmake_build

# Build python libs
%pyproject_wheel

%install
mkdir -p %{buildroot}%{_libdir}/

binding=static
install -p -m 0644 %{_vpath_builddir}/libonnx*.a  %{buildroot}%{_libdir}/

binding=shared
%cmake_install

# Install *.proto files
install -p "./onnx/"*.proto -t "%{buildroot}/%{_includedir}/onnx/"

%pyproject_install
%pyproject_save_files onnx

sed -i '1s|^#!/usr/bin/env python$|#!/usr/bin/env python3|' %{buildroot}%{python3_sitearch}/onnx/gen_proto.py

# Fix rpm-lint errors
sed -i '1s|^#!/usr/bin/env python$|#!/usr/bin/env python3|' %{buildroot}%{python3_sitearch}/onnx/backend/test/stat_coverage.py
sed -i '1s|^#!/usr/bin/env python$|#!/usr/bin/env python3|' %{buildroot}%{python3_sitearch}/onnx/defs/gen_doc.py
chmod +x \
    %{buildroot}%{python3_sitearch}/onnx/backend/test/stat_coverage.py \
    %{buildroot}%{python3_sitearch}/onnx/defs/gen_doc.py

%check
binding=shared

export LD_LIBRARY_PATH=%{buildroot}/%{_libdir}
%ifarch riscv64
export PYTEST_ADDOPTS="-k 'not test_float8_e4m3fn_negative_nan and \
not test_float8_e5m2_negative_nan and not test_maxpool_2d_uint8_cpu'"
%endif
%ifarch s390x
export PYTEST_ADDOPTS="-k 'not test_make_tensor_raw'"
%endif

%pytest

%files
%license LICENSE
%doc README.md
%{_libdir}/libonnx.so.%{so_version}{,.*}
%{_libdir}/libonnx_proto.so.%{so_version}{,.*}

%files devel
%{_libdir}/libonnx.so
%{_libdir}/libonnx_proto.so
%{_libdir}/cmake/ONNX
%{_includedir}/%{name}/

%files static
%{_libdir}/libonnx.a
%{_libdir}/libonnx_proto.a

%files -n python3-onnx -f %{pyproject_files}
%{_bindir}/backend-test-tools
%{_bindir}/check-model
%{_bindir}/check-node

%changelog
%autochangelog
