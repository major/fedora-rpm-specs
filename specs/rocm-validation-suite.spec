#
# Copyright Fedora Project Authors.
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to
# deal in the Software without restriction, including without limitation the
# rights to use, copy, modify, merge, publish, distribute, sublicense, and/or
# sell copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

%global upstreamname ROCmValidationSuite

%global pkg_libdir %{_lib}
%global pkg_llvm_prefix %{_libdir}/rocm/llvm

%global toolchain rocm
# hipcc does not support some clang flags
%global build_cxxflags %(echo %{optflags} | sed -e 's/-fcf-protection//' -e 's/-fcf-protection//' -e 's/-ffat-lto-objects//' -e 's/-flto=thin//' -e 's/-mtls-dialect=gnu2//')

%global _lto_cflags %{nil}

%bcond_with debug
%if %{with debug}
%global build_type DEBUG
%else
%global build_type RelWithDebInfo
%endif

Name:           rocm-validation-suite
Epoch:          1
Version:        1.8.0
Release:        %autorelease
Summary:        ROCm Validation Suite (rvs)

License:        MIT AND NCSA
# Only a few files are NCSA
# mem.so/README.md
# babel.so/include/rvs_memkernel.h
# mem.so/include/rvs_memkernel.h
# mem.so/include/rvs_memtest.h
# mem.so/src/rvs_memtest.cpp
# A comment from the README.md
#  This is a fork of the original, yet long-time unmaintained project at https://sourceforge.net/projects/cudagpumemtest/
# From inspection of cuda-memtest.tar.gz ver 1.1 the original copyright was kept
#
# Should be MIT
# https://github.com/ROCm/ROCmValidationSuite/issues/986
# cmake_modules/utils.cmake
Url:            https://github.com/ROCm/ROCmValidationSuite
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz

# From CMakeMXDataGeneratorDownload.cmake
%global mxdata_commit 12c016dc694139317feb2e23c59028fde70beaf4
%global mxdata_scommit %(c=%{mxdata_commit}; echo ${c:0:7})
# MIT
Source1:        https://github.com/ROCm/mxDataGenerator/archive/%{mxdata_commit}/mxDataGenerator-%{mxdata_scommit}.tar.gz

# TransferBench v1.69
%global tb_commit 5fbfa95a1111a7f33f20b9780e5f22bf739f82fa
Source2:        https://github.com/ROCm/TransferBench/archive/%{tb_commit}.tar.gz

# pciutils v3.7.0, pinned by RVS's CMakePciutilsDownload.cmake
%global pci_commit 864aecdea9c7db626856d8d452f6c784316a878c
Source3:        https://github.com/pciutils/pciutils/archive/%{pci_commit}.tar.gz

BuildRequires:  amdsmi-devel
BuildRequires:  chrpath
BuildRequires:  cmake
BuildRequires:  fdupes
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  hipblas-common-devel
BuildRequires:  hipblaslt-devel
BuildRequires:  hiprand-devel
BuildRequires:  numactl-devel
BuildRequires:  ninja-build
BuildRequires:  pciutils-devel
BuildRequires:  rocblas-devel
BuildRequires:  rocm-cmake
BuildRequires:  rocm-comgr-devel
BuildRequires:  rocm-compilersupport-macros
BuildRequires:  rocm-hip-devel
BuildRequires:  rocm-omp-devel
BuildRequires:  rocm-rpm-macros
BuildRequires:  rocm-runtime-devel
BuildRequires:  yaml-cpp-devel

ExclusiveArch:  x86_64

# RVS vendors these sources (headers at build time / static libs linked in),
# pinning each to the exact commit it was written and tested against. Advertise
# the pinned versions so the dependency solver can resolve against what RVS
# actually contains. These are pinned *capabilities* (exact-match '='), not the
# runtime shared-library packages -- RVS does not install those .so's.
#   mxDataGenerator has no upstream version, so it is advertised unversioned.
Provides:       bundled(mxdatagenerator)
Provides:       bundled(transferbench) = 1.69.00
Provides:       bundled(pciutils) = 3.7.0

%description
The ROCm Validation Suite (RVS) is a system validation and
diagnostics tool for monitoring, stress testing, detecting
and troubleshooting issues that affects the functionality
and performance of AMD GPU(s) operating in a
high-performance/AI/ML computing environment. RVS is enabled
using the ROCm software stack on a compatible software and
hardware platform.

%prep
%autosetup -n %{upstreamname}-%{version} -p1

# mxDataGenerator
tar xf %{SOURCE1}
mv mxDataGenerator-* mxDataGenerator
cp -p mxDataGenerator/LICENSE.md mxDataGenerator/LICENSE.mxDataGenerator.md

# TransferBench v1.69
tar xf %{SOURCE2}
mv TransferBench-%{tb_commit}/* external/TransferBench

# pciutils v3.7.0
tar xf %{SOURCE3}
mv pciutils-%{pci_commit} pciutils-src

# rvslib compiles src/pci_caps.cpp (calls pci_read_long/word, pci_write_byte)
# but never links libpci, so librvslib.so is left with undefined pci_* refs
# that Fedora's lld --no-allow-shlib-undefined rejects at the bin/rvs link.
# Add ${LIBPCI_TARGET} to rvslib's link line (both ROCM_CORE variants).
# NB: the v1.8.0 link lines end in a trailing -fopenmp; match it verbatim.
sed -i 's@target_link_libraries(${RVS_TARGET} ${AMD_SMI_LIB} ${ROCM_CORE} -fopenmp)@target_link_libraries(${RVS_TARGET} ${AMD_SMI_LIB} ${ROCM_CORE} ${LIBPCI_TARGET} -fopenmp)@' rvslib/CMakeLists.txt
sed -i 's@target_link_libraries(${RVS_TARGET} ${AMD_SMI_LIB} -fopenmp)@target_link_libraries(${RVS_TARGET} ${AMD_SMI_LIB} ${LIBPCI_TARGET} -fopenmp)@' rvslib/CMakeLists.txt
grep -n LIBPCI_TARGET rvslib/CMakeLists.txt

# fix shebang problem
sed -i '1i #!/bin/sh' rvs_os_helper.sh

# fing amdclang++
sed -i -e 's@"${ROCM_PATH}/lib/llvm/bin"@"%rocmllvm_bindir"@' \
       -e 's@/opt/rocm/core-${ROCM_MAJOR_VERSION}/lib/llvm@/%{_libdir}/rocm/llvm@g' \
       -e 's@/opt/rocm/lib/llvm@/%{_libdir}/rocm/llvm@g' \
       cmake_modules/RVSPackagedRpath.cmake
grep -n lib64 cmake_modules/RVSPackagedRpath.cmake

# Use the host libgomp OpenMP runtime
sed -i 's@-fopenmp@-fopenmp=libgomp@g' rvslib/CMakeLists.txt rvs/CMakeLists.txt rvs/tests.cmake gpup.so/tests.cmake

# Fix locations
sed -i 's@set(ROCR_INC_DIR ${HSA_INC_DIR})@set(ROCR_INC_DIR "%{_includedir}")@' CMakeLists.txt
sed -i 's@set(ROCR_LIB_DIR ${HSA_LIB_DIR})@set(ROCR_LIB_DIR "%{_libdir}")@' CMakeLists.txt

# Fix install
sed -i 's@set(CMAKE_INSTALL_PREFIX "/opt/rocm/extras-${ROCM_MAJOR_VERSION}"@set(CMAKE_INSTALL_PREFIX "%{_prefix}"@' CMakeLists.txt
sed -i 's@set(CPACK_PACKAGING_INSTALL_PREFIX "/opt/rocm/extras-${ROCM_MAJOR_VERSION}"@set(CPACK_PACKAGING_INSTALL_PREFIX "%{_prefix}"@' CMakeLists.txt

# Fix link
sed -i '/add_library(${RVS_TARGET} SHARED/a target_link_libraries(${RVS_TARGET} -lhipblaslt -lhiprand -lrocrand -lrocblas -lyaml-cpp -lpci -lamd_smi -lamdhip64 -lhsa-runtime64 -lgomp)' rvslib/CMakeLists.txt

%build
export ROCM_PATH=%{_prefix}
export HIPCC_PATH=%{_prefix}
%cmake -G Ninja \
       -DAMDGPU_TARGETS=%{rocm_gpu_list_default} \
       -DBUILD_TRANSFERBENCH_CLI=OFF \
       -DCMAKE_BUILD_TYPE=%{build_type} \
       -DCMAKE_C_COMPILER=%{rocmllvm_bindir}/amdclang \
       -DCMAKE_CXX_COMPILER=%{rocmllvm_bindir}/amdclang++ \
       -DCMAKE_INSTALL_LIBDIR=%{_lib} \
       -DCMAKE_INSTALL_PREFIX=%{_prefix} \
       -DHIP_PLATFORM=amd \
       -DMXDATAGENERATOR_INC_DIR=${PWD}/mxDataGenerator/lib/include \
       -DPCIUTILS_SRC_DIR=${PWD}/pciutils-src \
       -DRVS_BUILD_TESTS=FALSE

%cmake_build

%install
%cmake_install

# Extra license
rm -f %{buildroot}%{_prefix}/share/doc/rocm-validation-suite/LICENSE

# No devel package, remove devel like things
rm -rf %{buildroot}%{_includedir}
rm -rf %{buildroot}%{_libdir}/cmake

# The libdir/rvs/*.so are dlopened, the version and symlinks are not needed
L="libbabel libgpup libgst libiet libmem libpbqt libpeqt libpebb libpulse librcqt libtst"
for l in $L; do
    rm %{buildroot}%{_libdir}/rvs/$l.so{,.0}
    mv %{buildroot}%{_libdir}/rvs/$l.so.0.0.0 %{buildroot}%{_libdir}/rvs/$l.so
    chrpath -d %{buildroot}%{_libdir}/rvs/$l.so
done
rm %{buildroot}%{_libdir}/librvslib.so{,.0}
chrpath -d %{buildroot}%{_libdir}/librvslib.so.0.0.0
chrpath -d %{buildroot}%{_bindir}/rvs

# Clean up dupes
%fdupes %{buildroot}

%files
%license LICENSE mxDataGenerator/LICENSE.mxDataGenerator.md
%doc README.md
%{_bindir}/rvs
%{_datadir}/rocm-validation-suite/
%{_libdir}/librvslib.so.0.0.0
%{_libdir}/rvs/

%changelog
%autochangelog
