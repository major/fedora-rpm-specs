# The driver is a plug-in of the OpenCL loader, not a library for programs
%global __provides_exclude_from ^%{_libdir}/beignet/.*$

Name:           beignet
Version:        2.1.1
Release:        1%{?dist}
Summary:        OpenCL for Intel Ivy Bridge, Bay Trail and Haswell graphics

# BSD-3-Clause: compiler/llvm/llvm_scalarize.cpp
# HPND-sell-variant: compiler/backend/gen/gen_mesa_disasm.c
# MIT: encoder of the machine code, compiler/sys/intrusive_list.*, parts of runtime/intel and of the OpenCL library
# NCSA: some passes in compiler/llvm
# SunPro: some functions of compiler/libocl/tmpl/ocl_math*.cl
License:        LGPL-2.1-or-later AND BSD-3-Clause AND HPND-sell-variant AND MIT AND NCSA AND SunPro
URL:            https://github.com/ilgrad/beignet
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

# The kernels use the GPU through i915, these processors are x86 only
ExclusiveArch:  x86_64

BuildRequires:  clang
BuildRequires:  clang-devel
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  llvm
BuildRequires:  llvm-devel
BuildRequires:  ninja-build
BuildRequires:  opencl-headers
BuildRequires:  python3
BuildRequires:  pkgconfig(LLVMSPIRVLib)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libdrm_intel)
Requires:       opencl-filesystem
# beignet.a is the OpenCL C library as LLVM bitcode. The driver links it into kernels at run time
Provides:       beignet-static = %{version}-%{release}

%description
An OpenCL driver for the graphics of Intel processors of the third and fourth
generation (Ivy Bridge, Haswell) and Bay Trail. Mesa and the Intel Compute
Runtime have no OpenCL for them.

%prep
%autosetup
# Take the headers of the package opencl-headers, only cl_intel.h is our own
find include/CL -type f ! -name cl_intel.h -delete

%build
%cmake -G Ninja -DBEIGNET_STATIC_LLVM=OFF -DBEIGNET_TESTS=ON -DBEIGNET_ICD_DIR=%{_sysconfdir}/OpenCL/vendors
%cmake_build

%install
%cmake_install
rm %{buildroot}%{_libdir}/%{name}/COPYING*

%check
%ctest -L compiler

%files
%license COPYING licenses/Parts.txt
%doc README.md
# The headers, beignet-*.pch and beignet.a are read when a program calls clBuildProgram
%{_libdir}/%{name}/
%config(noreplace) %{_sysconfdir}/OpenCL/vendors/%{name}.icd

%changelog
* Fri Jan 01 2027 Ilia Gradina <ilgrad@fedoraproject.org> - 2.1.1-1
- New version: a kernel cannot overtake an earlier write into its buffer

* Fri Jan 01 2027 Ilia Gradina <ilgrad@fedoraproject.org> - 2.1.0-1
- New version: calculations with half, heavy kernels do not reset the GPU

* Fri Jan 01 2027 Ilia Gradina <ilgrad@fedoraproject.org> - 2.0.1-1
- New version, with the license notices of parts of the driver
- Provide beignet-static

* Thu Dec 31 2026 Ilia Gradina <ilgrad@fedoraproject.org> - 2.0.0-3
- Do not provide the private library

* Thu Dec 31 2026 Ilia Gradina <ilgrad@fedoraproject.org> - 2.0.0-2
- Name all licenses
- Build with the packaged OpenCL headers

* Thu Dec 31 2026 Ilia Gradina <ilgrad@fedoraproject.org> - 2.0.0-1
- Return to Fedora with a new upstream
