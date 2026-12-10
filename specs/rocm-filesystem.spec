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

%global rocm_release 10.2
%global rocm_patch 0
%global rocm_version %{rocm_release}.%{rocm_patch}

%bcond_with compat
%if %{with compat}
%global pkg_libdir lib
%global pkg_prefix %{_prefix}/lib64/rocm/rocm-%{rocm_release}
%global pkg_suffix %{rocm_release}
%global pkg_module rocm%{pkg_suffix}
%else
# This is a noarch package, _lib macro is 'lib', we need lib64
# So hardcode pkg_libdir to lib64
%global pkg_libdir lib64
%global pkg_prefix %{_prefix}
%global pkg_suffix %{nil}
%global pkg_module default
%endif

Name:           rocm-filesystem%{pkg_suffix}
Version:        %{rocm_version}
Release:        %autorelease

Summary:        ROCm directories

Url:            https://fedoraproject.org
License:        MIT

# the devel subpackage is only headers and cmake infra
BuildArch: noarch

%if %{with compat}
BuildRequires: rocm-filesystem
Requires: rocm-filesystem
%endif

%description
%{summary}

%prep
# Empty

%build
# Empty

%install

# Make directories users of rocm-rpm-modules will install to
%global modules_gpu_list gfx8 gfx9 gfx10 gfx11 gfx12 gfx906 gfx908 gfx90a gfx942 gfx950 gfx1031 gfx1036 gfx1100 gfx1101 gfx1102 gfx1103 gfx1150 gfx1151 gfx1152 gfx1153 gfx1200 gfx1201
for gpu in %{modules_gpu_list}; do
    mkdir -p %{buildroot}%{pkg_prefix}/%{pkg_libdir}/rocm/$gpu/lib/cmake
    mkdir -p %{buildroot}%{pkg_prefix}/%{pkg_libdir}/rocm/$gpu/bin
    mkdir -p %{buildroot}%{pkg_prefix}/%{pkg_libdir}/rocm/$gpu/include
done
for gpu in %{modules_gpu_list}; do
    for dir in "" /bin /include /lib /lib/cmake; do
        echo "%%dir %{pkg_prefix}/%{pkg_libdir}/rocm/$gpu$dir"
    done
done > gpu.files
mkdir -p %{buildroot}%{pkg_prefix}/%{pkg_libdir}/rocm/lib/cmake
mkdir -p %{buildroot}%{pkg_prefix}/%{pkg_libdir}/rocm/bin
mkdir -p %{buildroot}%{pkg_prefix}/%{pkg_libdir}/rocm/include

%if %{with compat}
mkdir -p %{buildroot}%{pkg_prefix}/bin
mkdir -p %{buildroot}%{pkg_prefix}/include
mkdir -p %{buildroot}%{pkg_prefix}/libexec
mkdir -p %{buildroot}%{pkg_prefix}/share/cmake
mkdir -p %{buildroot}%{pkg_prefix}/share/pkgconfig
mkdir -p %{buildroot}%{pkg_prefix}/%{pkg_libdir}/cmake
mkdir -p %{buildroot}%{pkg_prefix}/%{pkg_libdir}/pkgconfig
%endif

%files -f gpu.files
%if %{with compat}
%dir %{pkg_prefix}/
%dir %{pkg_prefix}/bin
%dir %{pkg_prefix}/include
%dir %{pkg_prefix}/libexec
%dir %{pkg_prefix}/share
%dir %{pkg_prefix}/share/cmake
%dir %{pkg_prefix}/share/pkgconfig
%dir %{pkg_prefix}/%{pkg_libdir}
%dir %{pkg_prefix}/%{pkg_libdir}/cmake
%dir %{pkg_prefix}/%{pkg_libdir}/pkgconfig
%endif
%dir %{pkg_prefix}/%{pkg_libdir}/rocm
%dir %{pkg_prefix}/%{pkg_libdir}/rocm/bin
%dir %{pkg_prefix}/%{pkg_libdir}/rocm/include
%dir %{pkg_prefix}/%{pkg_libdir}/rocm/lib

%changelog
%autochangelog
