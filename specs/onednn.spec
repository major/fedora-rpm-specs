%ifarch x86_64
%global toolchain clang
%global _lto_cflags %{nil}
%if 0%{?fedora} >= 45
%global omp_devel libomp22-devel
%global omp_libdir %{_libdir}/llvm22/lib64
%else
%global omp_devel libomp-devel
%global omp_libdir %{_libdir}
%endif
%endif

Name:           onednn
Version:        3.14.2
Release:        %autorelease
Summary:     The oneAPI Deep Neural Network Library

License:         Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND MIT
URL:               https://github.com/uxlfoundation/oneDNN
Source0:        %{url}/archive/v%{version}/onednn-%{version}.tar.gz
Source1:        onednn-test.in

# Workaround for an AltiVec bool clash from the bundled OpenCL headers that
# breaks the examples build on ppc64le. Drop once OpenCL-Headers#321 lands and
# third_party/opencl is updated.
# https://github.com/uxlfoundation/oneDNN/issues/6312
# https://github.com/KhronosGroup/OpenCL-Headers/issues/320
Patch0:         0001-examples-work-around-AltiVec-bool-clash-from-OpenCL-.patch

# This package only work in 64bit arches for now
ExclusiveArch:  x86_64 aarch64 ppc64le s390x

BuildRequires:  make
BuildRequires:  cmake
BuildRequires:  doxygen
BuildRequires:  gcc-c++
BuildRequires:  chrpath

%ifarch x86_64
BuildRequires:  intel-dpcpp
BuildRequires:  intel-dpcpp-devel
BuildRequires:  %{omp_devel}
BuildRequires:  oneapi-level-zero-devel
BuildRequires:  intel-level-zero-devel
BuildRequires:  intel-metrics-discovery-devel
%else
BuildRequires:  pkgconfig(OpenCL)
%endif

# Virtual provides mkldnn
Provides: mkldnn = %{version}-%{release}
Provides: mkl-dnn = %{version}-%{release}
Obsoletes: mkl-dnn < 1.3
# Provides oneDNN
Provides: oneDNN = %{version}-%{release}
%ifarch aarch64
Provides:       bundled(kleidiai)
%endif
%ifarch x86_64
Requires:       intel-dpcpp-runtime
%endif


%description
oneAPI Deep Neural Network Library (oneDNN) is an open-source cross-platform
performance library of basic building blocks for deep learning applications.
oneDNN is part of oneAPI. The library is optimized for Intel(R) Architecture
Processors, Intel Graphics, and Arm* 64-bit Architecture (AArch64)-based
processors. oneDNN has experimental support for the following architectures:
NVIDIA* GPU, OpenPOWER* Power ISA (PPC64), IBMz* (s390x), and RISC-V.

oneDNN is intended for deep learning applications and framework developers
interested in improving application performance on Intel CPUs and GPUs.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
%ifarch x86_64
Requires:       intel-dpcpp-devel
Requires:       oneapi-level-zero-devel
Requires:       opencl-headers
%endif

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%package        benchdnn
Summary:        benchdnn benchmark and test tool for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    benchdnn
benchdnn is a standalone correctness and performance benchmark for oneDNN
primitives. This package allows testing oneDNN functionality on target
hardware without requiring the full build environment.

%package        tests
Summary:        unit tests for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    tests
googletest-based unit tests for oneDNN. useful for validating oneDNN
functionality on target hardware.

%package        examples
Summary:        Example programs for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    examples
Compiled example programs demonstrating oneDNN usage, along with their source
code. Useful for learning how to use oneDNN primitives and the Graph API.


%prep
%autosetup -p1 -n oneDNN-%{version}


%build
%ifarch x86_64
llvm_major=$(set -o pipefail; rpm -q --qf '%%{VERSION}' %{omp_devel} | cut -d. -f1)
export CFLAGS="$CFLAGS -idirafter %{_prefix}/lib/clang/${llvm_major}/include"
export CXXFLAGS="$CXXFLAGS -idirafter %{_prefix}/lib/clang/${llvm_major}/include"
export LDFLAGS="$LDFLAGS -L%{omp_libdir}"
%endif
%cmake \
  -DDNNL_ARCH_OPT_FLAGS="" \
  -DDNNL_BUILD_EXAMPLES=ON \
  -DDNNL_BUILD_TESTS=ON \
%ifarch x86_64
  -DCMAKE_C_COMPILER=%{_bindir}/dpclang \
  -DCMAKE_CXX_COMPILER=%{_bindir}/dpclang++ \
  -DONEDNN_CPU_RUNTIME=OMP \
  -DONEDNN_GPU_RUNTIME=SYCL \
  -DONEDNN_OCL_INCLUDE_DIR=%{_includedir} \
  -DONEDNN_ZE_INCLUDE_DIR=%{_includedir}
%else
  -DONEDNN_GPU_RUNTIME=OCL
%endif

%cmake_build


%install
%cmake_install

# Remove docs
rm -rf %{buildroot}%{_docdir}/dnnl

rm -rf %{buildroot}%{_includedir}/KleidiAIOps %{buildroot}%{_libdir}/cmake/KleidiAIOps %{buildroot}%{_libdir}/libkleidiai_ops.a

# install benchdnn
install -d %{buildroot}%{_libexecdir}/onednn
install -pm0755 %{_vpath_builddir}/tests/benchdnn/benchdnn %{buildroot}%{_libexecdir}/onednn/
chrpath -d %{buildroot}%{_libexecdir}/onednn/benchdnn
cp -a %{_vpath_builddir}/tests/benchdnn/inputs %{buildroot}%{_libexecdir}/onednn/

# wrapper script for benchdnn
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/benchdnn << 'EOF'
#!/bin/sh
exec %{_libexecdir}/onednn/benchdnn "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/benchdnn

# install gtests
install -d %{buildroot}%{_libexecdir}/onednn/gtests
find %{_vpath_builddir}/tests/gtests -maxdepth 1 -type f -executable -name 'test_*' \
    -exec install -pm0755 {} %{buildroot}%{_libexecdir}/onednn/gtests/ \;
[ -f %{_vpath_builddir}/tests/api-c ] && \
  install -pm0755 %{_vpath_builddir}/tests/api-c %{buildroot}%{_libexecdir}/onednn/gtests/ || true
[ -f %{_vpath_builddir}/tests/test_c_symbols-c ] && \
  install -pm0755 %{_vpath_builddir}/tests/test_c_symbols-c %{buildroot}%{_libexecdir}/onednn/gtests/ || true

# strip build-tree RUNPATH from test binaries
find %{buildroot}%{_libexecdir}/onednn/gtests -type f -executable \
    -exec chrpath -d {} \; 2>/dev/null || true

# test runner script
sed -e 's|@LIBEXECDIR@|%{_libexecdir}|g' \
    %{SOURCE1} > %{buildroot}%{_bindir}/onednn-test
chmod 0755 %{buildroot}%{_bindir}/onednn-test

# install examples
install -d %{buildroot}%{_libexecdir}/onednn/examples
find %{_vpath_builddir}/examples -maxdepth 1 -type f -executable \
    -exec install -pm0755 {} %{buildroot}%{_libexecdir}/onednn/examples/ \;
find %{buildroot}%{_libexecdir}/onednn/examples -type f -executable \
    -exec chrpath -d {} \; 2>/dev/null || true

# install example sources for reference
install -d %{buildroot}%{_datadir}/onednn/examples
find examples -type f \( -name '*.cpp' -o -name '*.c' -o -name '*.h' -o -name '*.hpp' \) | while read -r f; do
    install -d "%{buildroot}%{_datadir}/onednn/$(dirname "$f")"
    install -pm0644 "$f" "%{buildroot}%{_datadir}/onednn/$f"
done


# Some ocl/gpu tests will fails if lacking an appropriate implementation
%check
%ifarch x86_64
%ctest -E "benchdnn|gpu|test_api_sycl"
%else
%{?_with_tests:
%ctest
}
%endif


%files
%license LICENSE THIRD-PARTY-PROGRAMS
%doc README.md CONTRIBUTING.md CODE_OF_CONDUCT.md
%{_libdir}/libdnnl.so.3
%{_libdir}/libdnnl.so.3.*


%files devel
%dir %{_includedir}/oneapi
%{_includedir}/oneapi/dnnl
%{_includedir}/dnnl*.h*
%{_libdir}/libdnnl.so
%dir %{_libdir}/cmake/dnnl
%{_libdir}/cmake/dnnl/*.cmake


%files benchdnn
%{_bindir}/benchdnn
%{_libexecdir}/onednn/benchdnn
%{_libexecdir}/onednn/inputs/


%files tests
%{_bindir}/onednn-test
%{_libexecdir}/onednn/gtests/


%files examples
%{_libexecdir}/onednn/examples/
%{_datadir}/onednn/examples/


%changelog
%autochangelog
