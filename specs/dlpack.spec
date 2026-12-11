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

Name:           dlpack
Version:        1.4
Release:        %autorelease
Summary:        Common in-memory tensor structure
License:        Apache-2.0
URL:            https://github.com/dmlc/%{name}
Source0:        %{url}/archive/refs/tags/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++

BuildArch:      noarch

%description
DLPack is an open in-memory tensor structure for sharing tensors among
frameworks. DLPack enables
* Easier sharing of operators between deep learning frameworks.
* Easier wrapping of vendor level operator implementations, allowing
  collaboration when introducing new devices/ops.
* Quick swapping of backend implementations, like different version of BLAS

%package devel
Summary:        Headers for %{name}
Provides:       %{name}-static = %{version}-%{release}

%description devel
DLPack is an open in-memory tensor structure for sharing tensors among
frameworks. DLPack enables
* Easier sharing of operators between deep learning frameworks.
* Easier wrapping of vendor level operator implementations, allowing
  collaboration when introducing new devices/ops.
* Quick swapping of backend implementations, like different version of BLAS

%prep
%autosetup -p1 -n %{name}-%{version}

# remove what is not needed
rm -rf .github apps contrib docs tests

%build
%cmake \
    -DBUILD_MOCK=OFF \
    -DBUILD_DOCS=OFF \
    -DCMAKE_INSTALL_LIBDIR=share

%cmake_build

%install
%cmake_install

%files devel
%license LICENSE
%doc README.md
%{_includedir}/dlpack
%{_datadir}/cmake/dlpack

%changelog
%autochangelog
