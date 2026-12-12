%global realname urdfdom_headers

Name:		urdfdom-headers
Version:	3.0.1
Release:	%autorelease
Summary:	The URDF (U-Robot Description Format) headers

License:	BSD-3-Clause
URL:		http://ros.org/wiki/urdf
Source0:	https://github.com/ros/%{realname}/archive/%{version}/%{realname}-%{version}.tar.gz
BuildArch:	noarch

# Install configs to arch independent paths
# https://github.com/ros/urdfdom_headers/issues/27
Patch0:		urdfdom-headers-1.1.2-fedora.patch

BuildRequires:	gcc
BuildRequires:	gcc-c++
BuildRequires:	cmake

%description
%{summary}

%package devel
Summary: The URDF (U-Robot Description Format) headers
Requires: pkgconfig
BuildArch: noarch
Provides: %{name}-static = %{version}-%{release}

%description devel
The URDF (U-Robot Description Format) headers provides core data structure
headers for URDF.

For now, the details of the URDF specifications reside on
http://ros.org/wiki/urdf

%prep
%autosetup -Sgendiff -p1 -n %{realname}-%{version}

%build
%cmake -DCMAKE_BUILD_TYPE:STRING=Release
%cmake_build

%check
# No test defined

%install
%cmake_install

%files devel
%license LICENSE
%doc README.md
%{_includedir}/urdfdom_headers
%{_datadir}/pkgconfig/*.pc
%{_datadir}/%{realname}

%changelog
%autochangelog
