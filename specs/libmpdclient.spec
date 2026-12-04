Summary:       Library for interfacing Music Player Daemon
Name:          libmpdclient
Version:       2.27
Release:       %autorelease
License:       BSD-2-Clause OR BSD-3-Clause
URL:           https://www.musicpd.org/
Source0:       %{url}download/libmpdclient/2/libmpdclient-%{version}.tar.xz

BuildRequires: doxygen
BuildRequires: meson
BuildRequires: gcc

%package devel
Summary: Header files for developing programs with %{name}
Requires: %{name} = %{version}-%{release}

%description
A stable, documented, asynchronous API library for interfacing MPD
in the C, C++ & Objective C languages.

%description devel
%{name}-devel is a sub-package which contains header files and
libraries for developing programs with %{name}.

%prep
%autosetup

%build
%meson -D documentation=true
%meson_build

%install
%meson_install
# move the API documentation to the devel package
mkdir -p %{buildroot}%{_defaultdocdir}/%{name}-devel
mv %{buildroot}%{_defaultdocdir}/%{name}/html %{buildroot}%{_defaultdocdir}/%{name}-devel
rm %{buildroot}%{_defaultdocdir}/%{name}/BSD-[23]-Clause.txt

%files
%license LICENSES/BSD-2-Clause.txt LICENSES/BSD-3-Clause.txt
%doc AUTHORS README.rst NEWS
%{_libdir}/libmpdclient.so.2*

%files devel
%{_defaultdocdir}/%{name}-devel
%{_libdir}/libmpdclient.so
%{_libdir}/pkgconfig/libmpdclient.pc
%{_includedir}/mpd/

%changelog
%autochangelog
