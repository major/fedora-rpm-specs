%global toolchain clang
%global _vpath_srcdir sdk
%global __provides_exclude_from ^%{_libdir}/pti/.*$

Name:           intel-pti-gpu
Version:        1.3.0
Release:        %autorelease
Summary:        Intel Profiling Tools Interface for GPU

License:        MIT AND Apache-2.0 WITH LLVM-exception AND (BSD-3-Clause OR GPL-2.0-only)
URL:            https://github.com/intel/pti-gpu
Source0:        %{url}/archive/pti-%{version}/pti-gpu-pti-%{version}.tar.gz

Patch0:         0001-dlopen-versioned-xptifw.patch
Patch1:         0002-use-system-ittapi.patch

ExclusiveArch:  x86_64

BuildRequires:  cmake
BuildRequires:  doxygen
BuildRequires:  gmock-devel
BuildRequires:  gtest-devel
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  intel-dpcpp
BuildRequires:  intel-dpcpp-xptifw-devel
BuildRequires:  intel-level-zero-devel
BuildRequires:  ittapi-devel
BuildRequires:  ninja-build
BuildRequires:  oneapi-level-zero-devel
BuildRequires:  patchelf
BuildRequires:  python3
BuildRequires:  python3-breathe
BuildRequires:  python3-sphinx
BuildRequires:  python3-sphinx-book-theme
BuildRequires:  spdlog-devel

Requires:       intel-level-zero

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

%package doc
Summary:        Documentation for %{name}
BuildArch:      noarch

%description doc
HTML documentation for the Intel Profiling Tools Interface for GPU,
including getting-started guides, code samples, and API references for
tracing, callbacks, hardware metrics, and PC sampling.

%package examples
Summary:        Examples for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description examples
Compiled SYCL programs demonstrating GPU tracing, callbacks, hardware
metrics, and PC sampling with the Intel Profiling Tools Interface for
GPU. The examples are installed in %{_libexecdir}/%{name}/examples.
Most require a compatible Intel GPU and driver.

%prep
%autosetup -n pti-gpu-pti-%{version} -p1
rm -r tools
rm -r sdk/docker sdk/third-party

%build
%cmake -G Ninja \
    -DCMAKE_C_COMPILER=%{_libdir}/dpcpp/bin/clang \
    -DCMAKE_CXX_COMPILER=%{_libdir}/dpcpp/bin/clang++ \
    -DBUILD_TESTING=ON \
    -DPTI_BUILD_TESTING=ON \
    -DPTI_BUILD_SAMPLES=ON \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON
%cmake_build --target all docs
rm -r %{_vpath_builddir}/docs/sphinx/build/html/.doctrees
rm %{_vpath_builddir}/docs/sphinx/build/html/.buildinfo
for image in pytorch_metrics_perfetto.png pytorch_trace_perfetto.png; do
    cmp %{_vpath_builddir}/docs/sphinx/build/html/_images/"$image" \
        %{_vpath_builddir}/docs/sphinx/build/html/_static/"$image"
    ln -sf ../_images/"$image" %{_vpath_builddir}/docs/sphinx/build/html/_static/"$image"
done

%install
%cmake_install
rm -r %{buildroot}%{_docdir}/pti
install -d %{buildroot}%{_libexecdir}/%{name}/examples
install -pm0755 %{_vpath_builddir}/bin/dpc_gemm %{_vpath_builddir}/bin/dpc_gemm_threaded \
    %{_vpath_builddir}/bin/view_record_versioned %{_vpath_builddir}/bin/vec_sqadd \
    %{_vpath_builddir}/bin/callback %{_vpath_builddir}/bin/metrics_scope \
    %{_vpath_builddir}/bin/metrics_perf %{_vpath_builddir}/bin/pc_sampling \
    %{_vpath_builddir}/bin/pc_sampling_profiler_gemm %{buildroot}%{_libexecdir}/%{name}/examples/
for example in %{buildroot}%{_libexecdir}/%{name}/examples/*; do
    patchelf --remove-rpath "$example"
done

%check
%ctest --no-tests=error -R '^(ClockConverterTest|SegmentMappingTest|StringPoolTest)[.]'

%files
%license LICENSE
%doc sdk/README.md
%{_libdir}/libpti_view.so.*
%dir %{_libdir}/pti
%{_libdir}/pti/libpti.so

%files devel
%{_includedir}/pti/
%{_libdir}/libpti_view.so
%{_libdir}/cmake/pti/

%files doc
%license LICENSE
%doc %{_vpath_builddir}/docs/sphinx/build/html

%files examples
%license LICENSE
%dir %{_libexecdir}/%{name}
%{_libexecdir}/%{name}/examples/

%changelog
%autochangelog
