Name:           libslirp
Version:        4.9.8
%global forgeurl https://gitlab.freedesktop.org/slirp/%{name}
%global tag v%{version}
%global archiveext tar.gz
%forgemeta
# The tag is a release, not a snapshot; do not let forgemeta add a git prefix.
%global distprefix %{nil}
Release:        %autorelease
Summary:        A general purpose TCP-IP emulator

# check the SPDX tags in source files for details
License:        BSD-3-Clause AND MIT
URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  pkgconfig(glib-2.0)

%description
A general purpose TCP-IP emulator used by virtual machine hypervisors
to provide virtual networking services.


%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.


%prep
%forgesetup

%build
%meson
%meson_build


%install
%meson_install


%check
%meson_test


%files
%license COPYRIGHT LICENSE
%doc README.md CHANGELOG.md
%{_libdir}/%{name}.so.*

%files devel
%dir %{_includedir}/slirp/
%{_includedir}/slirp/*
%{_libdir}/%{name}.so
%{_libdir}/pkgconfig/slirp.pc


%changelog
%autochangelog
