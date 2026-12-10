%global ittapi_version 3.26.8
%global _vpath_srcdir sdk
%global __provides_exclude_from ^%{_libdir}/pti/.*$

Name:           intel-pti-gpu
Version:        1.2.0
Release:        %autorelease
Summary:        Intel Profiling Tools Interface for GPU

License:        MIT AND Apache-2.0 WITH LLVM-exception AND (BSD-3-Clause OR GPL-2.0-only)
URL:            https://github.com/intel/pti-gpu
Source0:        %{url}/archive/pti-%{version}/pti-gpu-pti-%{version}.tar.gz
Source1:        https://github.com/intel/ittapi/archive/v%{ittapi_version}/ittapi-%{ittapi_version}.tar.gz

Patch0:         0001-dlopen-versioned-xptifw.patch

ExclusiveArch:  x86_64

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  intel-dpcpp-xptifw-devel
BuildRequires:  intel-level-zero-devel
BuildRequires:  ninja-build
BuildRequires:  oneapi-level-zero-devel
BuildRequires:  python3
BuildRequires:  spdlog-devel

Requires:       intel-level-zero

Provides:       bundled(ittapi) = %{ittapi_version}

%description
Intel Profiling Tools Interface (PTI) is a library for collecting
performance data of applications running on Intel GPUs.  It traces
Level Zero, SYCL and ITT activity and provides kernel timing, memory
operation, metrics and PC sampling data through a C API.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers, CMake configuration and the linker library for developing
applications that use %{name}.

%prep
%autosetup -n pti-gpu-pti-%{version} -a1 -p1
rm -r build_utils chapters loader samples tests tools utils
rm -r sdk/docker sdk/samples sdk/test sdk/third-party

%build
%cmake -G Ninja \
    -DBUILD_TESTING=OFF \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    -DFETCHCONTENT_SOURCE_DIR_ITTAPI=%{_builddir}/pti-gpu-pti-%{version}/ittapi-%{ittapi_version}
%cmake_build

%install
%cmake_install
rm -r %{buildroot}%{_docdir}/pti

%files
%license LICENSE
%license ittapi-%{ittapi_version}/LICENSES/BSD-3-Clause.txt
%license ittapi-%{ittapi_version}/LICENSES/GPL-2.0-only.txt
%doc sdk/README.md
%{_libdir}/libpti_view.so.*
%dir %{_libdir}/pti
%{_libdir}/pti/libpti.so

%files devel
%{_includedir}/pti/
%{_libdir}/libpti_view.so
%{_libdir}/cmake/pti/

%changelog
%autochangelog
