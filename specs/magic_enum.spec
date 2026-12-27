%global debug_package %{nil}

%global common_description %{expand:
Magic Enum is a header-only C++17 library that provides static reflection for
enums, working with any enum type without any macro or boilerplate code.}

Name:           magic_enum
Version:        0.10.0
Release:        %autorelease
Summary:        Static reflection for enums for modern C++

License:        MIT
URL:            https://github.com/Neargye/magic_enum
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  catch2-devel
BuildRequires:  cmake
BuildRequires:  gcc-c++

%description    %{common_description}

%package        devel
BuildArch:      noarch
Summary:        %{summary}
Provides:       %{name}-static = %{version}-%{release}

%description    devel %{common_description}

%prep
%autosetup -p1

%build
%cmake
%cmake_build

%install
%cmake_install

# This is meant for use with ROS and isn't actually useful
rm %{buildroot}%{_datadir}/%{name}/package.xml
# Already included in %%license
rm %{buildroot}%{_datadir}/%{name}/LICENSE

%check
%ctest

%files devel
%license LICENSE
%doc README.md doc
%{_includedir}/%{name}/%{name}*.hpp
%{_datadir}/cmake/%{name}/
%{_datadir}/pkgconfig/%{name}.pc

%changelog
%autochangelog
