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
#
%global upstreamname rdc

%bcond_with preview
%if %{with preview}
%global rocm_release 10.2
%else
%global rocm_release 10.2
%endif
%global rocm_patch 0
%global pkg_src therock-%{rocm_release}
%global rocm_version %{rocm_release}.%{rocm_patch}

%bcond_with compat
%if %{with compat}
%global pkg_libdir lib
%global pkg_prefix %{_prefix}/lib64/rocm/rocm-%{rocm_release}
%global pkg_suffix %{rocm_release}
%global skip_install_rpath OFF
%else
%global pkg_libdir %{_lib}
%global pkg_prefix %{_prefix}
%global pkg_suffix %{nil}
%global skip_install_rpath ON
%endif

%global toolchain rocm
# hipcc does not support some clang flags
%global build_cxxflags %(echo %{optflags} | sed -e 's/-fstack-protector-strong/-Xarch_host -fstack-protector-strong/' -e 's/-fcf-protection/-Xarch_host -fcf-protection/' -e 's/-mtls-dialect=gnu2//')

%bcond_with debug
%if %{with debug}
%global build_type DEBUG
%else
%global build_type RelWithDebInfo
%endif

%global gpu_list %{rocm_gpu_list_default}
%global _gpu_list gfx1100

Name:           rocm-rdc%{pkg_suffix}
Version:        %{rocm_version}
%if %{with preview}
Release:        0%{?dist}
%else
Release:        2%{?dist}
%endif
Summary:        ROCm Data Center Tool

URL:            https://github.com/ROCm/rocm-systems
License:        MIT AND NCSA
# The main license is MIT
# These are the files that are NCSA
# cmake_modules/utils.cmake
# include/rdc_modules/kernels/binary_search_kernels.cl
# rdc_libs/rdc_modules/kernels/binary_search_kernels.cl
# rdc_libs/rdc_modules/kernels/gpuReadWrite_kernels.cl
# tests/rdc_tests/test_utils.cc
# tests/rdc_tests/test_utils.h
# tools/run_github_actions_locally.sh

Source0:        %{url}/releases/download/%{pkg_src}/%{upstreamname}.tar.gz#/%{upstreamname}-%{version}.tar.gz

# ROCm is only x86_64 for now
ExclusiveArch:  x86_64

BuildRequires:  amdsmi%{pkg_suffix}-devel
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  grpc-devel
BuildRequires:  libcap-devel
BuildRequires:  libdrm-devel
BuildRequires:  python3dist(cppheaderparser)
BuildRequires:  protobuf-devel
BuildRequires:  rocm-comgr%{pkg_suffix}-devel
BuildRequires:  rocm-compilersupport%{pkg_suffix}-macros
BuildRequires:  rocm-filesystem%{pkg_suffix}
BuildRequires:  rocm-runtime%{pkg_suffix}-devel
BuildRequires:  rocm-rpm-macros%{pkg_suffix}

Requires:       amdsmi%{pkg_suffix}
Requires:       rocm-filesystem%{pkg_suffix}
Requires:       rocm-hip%{pkg_suffix}

%description
ROCm Data Center Tool (RDC)
The ROCm Data Center Tool simplifies the administration and addresses
key infrastructure challenges in AMD GPUs in cluster and data center
environments. The main features are:

* GPU telemetry
* GPU statistics for jobs
* Integration with third-party tools
* Open source

%package devel
Summary:        The %{name} development package
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       rocm-filesystem%{pkg_suffix}

%description devel
The headers of libraries for %{name}.

%prep
%autosetup -p3 -n %{upstreamname}

# Use the system gRPC
sed -i -e 's@${GRPC_DESIRED_VERSION}@@' CMakeLists.txt
# Use the system Protobuf
sed -i -e 's@protobuf HINTS ${GRPC_ROOT} CONFIG@Protobuf CONFIG@' CMakeLists.txt
# Location of call_op_set is a little different on Fedora
sed -i -e 's@grpcpp/impl/call_op_set.h@grpcpp/impl/codegen/call_op_set.h@' server/src/rdc_api_service.cc

%build
%cmake \
    -DGPU_TARGETS=%{gpu_list} \
    -DBUILD_FILE_REORG_BACKWARD_COMPATIBILITY=OFF \
    -DBUILD_RASLIB=OFF \
    -DBUILD_SHARED_LIBS=ON \
    -DBUILD_STANDALONE=ON \
    -DBUILD_RVS=OFF \
    -DCMAKE_BUILD_TYPE=%{build_type} \
    -DCMAKE_CXX_COMPILER=%rocmllvm_bindir/amdclang++ \
    -DCMAKE_C_COMPILER=%rocmllvm_bindir/amdclang \
    -DCMAKE_INSTALL_LIBDIR=%{pkg_libdir} \
    -DCMAKE_INSTALL_PREFIX=%{pkg_prefix} \
    -DCMAKE_INSTALL_RPATH=%{pkg_prefix}/%{pkg_libdir} \
    -DCMAKE_SKIP_RPATH=%{skip_install_rpath} \
    -DCMAKE_SKIP_INSTALL_RPATH=%{skip_install_rpath} \
    -DHIP_PLATFORM=amd \
    -DROCM_SYMLINK_LIBS=OFF \
    -DROCM_DIR=%{pkg_prefix}

%cmake_build

%install
%cmake_install

rm -f %{buildroot}%{pkg_prefix}/share/doc/rdc/LICENSE.md

# rocm-rdc.x86_64: W: unstripped-binary-or-object /usr/lib64/rdc/hsaco/gfx1010/binary_search_kernels.hsaco
%rocmllvm_bindir/llvm-strip %{buildroot}%{pkg_prefix}/%{pkg_libdir}/rdc/hsaco/*/*.hsaco

# rocm-rdc.x86_64: E: non-executable-script /usr/libexec/rdc/authentication/01gen_root_cert.sh 644 /bin/bash
chmod a+x %{buildroot}%{pkg_prefix}/libexec/rdc/authentication/*.sh

%files
%license LICENSE.md
%doc README.md
%dir %{pkg_prefix}/share/rdc
%dir %{pkg_prefix}/%{pkg_libdir}/rdc
%{pkg_prefix}/bin/rdc*
%{pkg_prefix}/share/rdc/conf/
%{pkg_prefix}/%{pkg_libdir}/librdc.so.1{,.*}
%{pkg_prefix}/%{pkg_libdir}/librdc_bootstrap.so.1{,.*}
%{pkg_prefix}/%{pkg_libdir}/librdc_client.so.1{,.*}
%{pkg_prefix}/%{pkg_libdir}/rdc/librdc_rocr.so.1{,.*}
%{pkg_prefix}/%{pkg_libdir}/rdc/hsaco/
%{pkg_prefix}/libexec/rdc/

%files devel
%{pkg_prefix}/share/rdc/example/
%{pkg_prefix}/include/rdc/
%{pkg_prefix}/%{pkg_libdir}/librdc.so
%{pkg_prefix}/%{pkg_libdir}/librdc_bootstrap.so
%{pkg_prefix}/%{pkg_libdir}/librdc_client.so
%{pkg_prefix}/%{pkg_libdir}/rdc/librdc_rocr.so
%{pkg_prefix}/%{pkg_libdir}/cmake/rdc/

%changelog
* Fri Dec 11 2026 Neil Hanlon <neil@shrug.pw> - 10.2.0-2
- Rebuild for grpc 1.75.1
- Drop protobuf-devel < 4 pin (conflicts with grpc-devel's pkgconfig(upb) requirement)
- Fix protobuf CMake CONFIG sed to keep CONFIG mode (was stripping it, causing a
  partial target set when grpc's own CONFIG-mode pull runs)

* Sun Nov 29 2026 Tom Rix <Tom.Rix@amd.com> - 10.2.0-1
- Update to 10.2

* Sun Oct 11 2026 Tom Rix <Tom.Rix@amd.com> - 10.1.0-1
- Update to 10.1

* Fri Sep 25 2026 Benjamin A. Beasley <code@musicinmybrain.net> - 10.0.0-2
- Rebuilt for abseil-cpp 20260817.0

* Mon Sep 21 2026 Tom Rix <Tom.Rix@amd.com> - 10.0.0-1
- Update to 10.0

* Mon Aug 3 2026 Tom Rix <Tom.Rix@amd.com> - 7.2.1-5
- Add --with preview

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 7.2.1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 24 2026 Benjamin A. Beasley <code@musicinmybrain.net> - 7.2.1-3
- Rebuilt for abseil-cpp 20260526.0

* Sun Jun 7 2026 Tom Rix <Tom.Rix@amd.com> - 7.2.1-2
- merge compat changes

* Wed Apr 8 2026 Tom Rix <Tom.Rix@amd.com> - 7.2.1-1
- Update to 7.2.1

* Wed Feb 11 2026 Tom Rix <Tom.Rix@amd.com> - 7.2.0-1
- Update to 7.2.0

* Sun Feb 01 2026 Benjamin A. Beasley <code@musicinmybrain.net> - 7.1.1-2
- Rebuilt for abseil-cpp 20260107.0

* Fri Jan 16 2026 Tom Rix <Tom.Rix@amd.com> - 7.1.1-1
- Initial package

