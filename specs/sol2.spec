
%global debug_package %{nil}

%global forgeurl https://github.com/ThePhD/sol2
Version: 3.5.0
Release:        %{autorelease}
%global tag v%{version}


%forgemeta

Name:           sol2
Summary:        a C++ <-> Lua API wrapper with advanced features and top notch performance
License:        MIT
URL:            %{forgeurl}
Source:         %{forgesource}
# upstream patches needed for lua-5.5 patch
Patch0:         309f8dd45b1a73174ff869021e9f83c000d5bdf1.patch
Patch1:         c1f95a773c6f8f4fde8ca3efe872e7286afe4444.patch
# patch from https://github.com/ThePhD/sol2/pull/1723 submitted upstream for lua-5.5 support
Patch2:         1723.patch

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  g++
BuildRequires:  ninja-build
BuildRequires:  lua-devel >= 5.4
BuildRequires:  doxygen
BuildRequires:  python3-sphinx
BuildRequires:  python3-breathe


%description
%{summary}.

%package devel
Summary:        Development libraries and header files for %{name}
Requires:  lua-devel >= 5.4

%description devel
%{summary}.

%package devel-docs
Summary:        API documentation for %{name}-devel
Requires: %{name}-devel = %{version}-%{release}
BuildArch:  noarch

%description devel-docs
%{summary}.

%prep
%{forgesetup}
%patch -P 0 -p1
%patch -P 1 -p1
%patch -P 2 -p1

%build
%cmake -G Ninja \
                -DSOL2_CI=ON \
                -DSOL2_BUILD_LUA=OFF \
                -DSOL2_LUA_VERSION=5.5 \
                -DSOL2_DOCS=ON

%cmake_build

%install
%cmake_install


#diabling tests as package tests require internet connection


%files devel
%{_includedir}/sol/
%{_datadir}/cmake/sol2/
%{_datadir}/pkgconfig/sol2.pc
%doc README.md
%license LICENSE.txt

%files devel-docs
%doc %{_datadir}/doc/sol2/
%exclude %{_datadir}/doc/sol2/sphinx/.*


%changelog
%autochangelog
