# For deep debugging we need to build binaries with extra debug info
%bcond debug 0



Name:           mariadb-connector-odbc
Version:        3.2.11
Release:        1%{?with_debug:.debug}%{?dist}
Summary:        The MariaDB Native Client library (ODBC driver)
License:        LGPL-2.1-or-later
Source:         https://archive.mariadb.org/connector-odbc-%{version}/%{name}-%{version}-src.tar.gz
Source1:        10-mariadb.ini
Patch1:         upstream_PR-77_typo-causing-FTBFS-on-several-arches.patch
Url:            https://mariadb.org/en/
# Online documentation can be found at: https://mariadb.com/docs/connectors/mariadb-connector-odbc

BuildRequires:  cmake unixODBC-devel gcc-c++
BuildRequires:  mariadb-connector-c-devel >= 3.4.12

%description
MariaDB Connector/ODBC is a standardized, LGPL licensed database driver using
the industry standard Open Database Connectivity (ODBC) API. It supports ODBC
Standard 3.5, can be used as a drop-in replacement for MySQL Connector/ODBC,
and it supports both Unicode and ANSI modes.

%package        devel
Summary:        Development files for the %{name}
Requires:       %{name} = %{version}-%{release}

%description    devel
Header files for %{name} that make developing projects with
this connector easier.


%prep
%autosetup -p1 -n %{name}-%{version}-src

sed -i -e "s|/usr/include/mariadb|$(pkg-config --variable=includedir libmariadb)|" CMakeLists.txt


%build

%cmake \
       -DCMAKE_BUILD_TYPE="%{?with_debug:Debug}%{!?with_debug:RelWithDebInfo}" \
       -DMARIADB_LINK_DYNAMIC="$(pkg-config --variable=libdir libmariadb)/libmariadb.so" \
       \
       -DINSTALL_LAYOUT=%{!?flatpak:RPM}%{?flatpak:DEFAULT} \
       -DINSTALL_LIBDIR="%{_lib}/odbc" \
       -DINSTALL_LIB_SUFFIX="%{_lib}/odbc" \
       -DINSTALL_PCDIR="%{_lib}/pkgconfig" \
       -DINSTALL_DOCDIR="%{_defaultdocdir}/%{name}" \
       -DINSTALL_LICENSEDIR="%{_defaultlicensedir}/%{name}" \
       \
       -DCMAKE_C_FLAGS_DEBUG="-O0 -g" \
       -DCMAKE_CXX_FLAGS_DEBUG="-O0 -g" \
       \
       -DCMAKE_SKIP_RPATH=YES \
       -DCMAKE_SKIP_INSTALL_RPATH=YES

cmake -B %_vpath_builddir -N -LAH

%cmake_build



%install
%cmake_install

# ODBC driver registration drop-in snippet
mkdir -p %{buildroot}%{_prefix}/lib/odbc/odbcinst.d
install -m644 %{SOURCE1} %{buildroot}%{_prefix}/lib/odbc/odbcinst.d/


%files
%license COPYING
%doc     README

# unixODBC driver plugin; unversioned because it is loaded by name
%dir %{_libdir}/odbc
%{_libdir}/odbc/libmaodbc.so

# Example configuration file for UnixODBC
%{_pkgdocdir}/maodbc.ini

# ODBC driver registration drop-in snippet
%dir %{_prefix}/lib/odbc
%dir %{_prefix}/lib/odbc/odbcinst.d
%{_prefix}/lib/odbc/odbcinst.d/10-mariadb.ini

%files    devel
%dir %{_includedir}/mariadb/
%{_includedir}/mariadb/sqlmariadb.h

# Pkgconfig
%{_libdir}/pkgconfig/libmaodbc.pc

%changelog
%autochangelog
