Name:           md4qt
Version:        5.4.4
Release:        1%{?dist}
Summary:        C++ library for parsing Markdown.

License:        BSD-2-Clause AND CC-BY-4.0 AND CC-BY-SA-4.0 AND CC0-1.0 AND MIT
URL:            https://invent.kde.org/libraries/md4qt
Source0:        https://download.kde.org/stable/%{name}/%{version}/%{name}-%{version}.tar.xz

BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  extra-cmake-modules

BuildRequires:  cmake(Qt6Core)

%description
md4qt is a static C++ library for parsing Markdown.

%package devel
Summary:  Development files for %{name}
Provides: %{name}-static = %{version}-%{release}
Requires: cmake(Qt6Core)

%description devel
md4qt is a static C++ library for parsing Markdown.

%prep
%autosetup -p1

%conf
%cmake_kf6

%build
%cmake_build


%install
%cmake_install

%check
%ctest

%files devel
%license LICENSES/*
%doc README.md
%{_includedir}/md4qt/
%{_kf6_libdir}/libmd4qt.a
%{_kf6_libdir}/cmake/md4qt/


%changelog
* Mon Nov 30 2026 Steve Cossette <farchord@gmail.com> - 5.4.4-1
- Initial release
