Name:           python-pybase64
Version:        1.5.2
Release:        %autorelease
Summary:        Fast Base64 encoding/decoding in python
License:        BSD-2-Clause
URL:            https://github.com/mayeut/pybase64

Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/pybase64-%{version}.tar.gz

%global base64_version 0.5.3
Source1:        https://github.com/aklomp/base64/archive/refs/tags/v%{base64_version}.tar.gz#/base64-%{base64_version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  python3-devel
BuildRequires:  python3dist(pytest)

%global _description %{expand:
This project is a wrapper on libbase64.
It aims to provide a fast base64 implementation for base64 encoding/decoding.
}

%description %_description

%package -n     python3-pybase64
Summary:        %{summary}
Provides:       bundled(base64) = %{base64_version}

%description -n python3-pybase64 %_description

%prep
%autosetup -p1 -n pybase64-%{version}

tar xf %{SOURCE1}
rm -rf base64
mv base64-%{base64_version} base64

# Need debuginfo
sed -i -e 's@build_type = "Release"@build_type = "RelWithDebInfo"@' setup.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l pybase64

%check
%pyproject_check_import
%pytest

%files -n python3-pybase64 -f %{pyproject_files}
%doc README.rst
%{_bindir}/pybase64

%changelog
%autochangelog
