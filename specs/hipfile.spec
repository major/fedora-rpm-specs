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
%global upstreamname hipfile

%global rocm_release 10.2
%global rocm_patch 0
%global rocm_version %{rocm_release}.%{rocm_patch}

Name:       hipfile
Version:    %{rocm_version}
Release:    %autorelease
Summary:    Direct-to-GPU IO for AMD's ROCm platform

License:    MIT
URL:        https://github.com/ROCm/rocm-systems
Source0:    %{url}/releases/download/therock-%{rocm_release}/%{upstreamname}.tar.gz#/%{upstreamname}-%{version}.tar.gz

ExclusiveArch: x86_64

BuildRequires: cmake
BuildRequires: gcc-c++
BuildRequires: libmount-devel
BuildRequires: rocm-cmake
BuildRequires: rocm-compilersupport-macros
BuildRequires: rocm-hip-devel
BuildRequires: rocm-rpm-macros
BuildRequires: rocprofiler-register-devel
BuildRequires: taskflow-devel

Requires:      python3

%description
hipFile is AMD's Infinity Storage library that provides direct-to-GPU I/O
for the ROCm platform. The library provides a C API for synchronous,
asynchronous, and batch I/O operations. hipFile automatically falls back to
POSIX I/O when operations are unable to use the direct-to-GPU path.

%package devel
Summary:    Libraries and headers for %{name}
Requires:   %{name}%{?_isa} = %{version}-%{release}

%description devel
%{summary}

%prep
%autosetup -p3 -n %{upstreamname}

# Use the system taskflow
rm -rf third-party/taskflow
# args.h is only used by the test suite
rm -f third-party/args.h

%build

%cmake \
    -DCMAKE_C_COMPILER=%rocmllvm_bindir/amdclang \
    -DCMAKE_CXX_COMPILER=%rocmllvm_bindir/amdclang++ \
    -DCMAKE_INSTALL_LIBDIR=%{_lib} \
    -DROCM_VERSION=%{rocm_version} \
    -DBUILD_TESTING=OFF \
    -DHIPFILE_ROCPROFILER_REGISTER=ON \
    -DHIPFILE_INSTALL_EXAMPLES=OFF

%cmake_build

%install
%cmake_install

# Extra license
rm -f %{buildroot}%{_prefix}/share/doc/hipfile/LICENSE.md

%files
%license LICENSE.md
%doc README.md CHANGELOG.md
%{_bindir}/ais-check
%{_bindir}/ais-stats
%{_libdir}/libhipfile.so.0{,.*}

%files devel
%{_includedir}/hipfile.h
%{_includedir}/hipfile-api-trace.h
%{_libdir}/cmake/hipfile/
%{_libdir}/libhipfile.so

%changelog
%autochangelog

