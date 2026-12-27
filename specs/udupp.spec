# The version of UDUNITS-2 whose interface is replaced
%global udunits2_version 2.2.28

Name:           udupp
Version:        0.1.0
Release:        %autorelease
Summary:        Parsing, conversion and arithmetic of units of measurement

# The library is MIT. The database, which is embedded in the binaries,
# derives from that of UDUNITS-2, which is UCAR.
License:        MIT AND UCAR
URL:            https://github.com/r-quantities/%{name}
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
# For the layer of compatibility, which is tested in C
BuildRequires:  gcc
# For the tests of UDUNITS-2
BuildRequires:  CUnit-devel
# For the tests of the examples in the documentation
BuildRequires:  python3

%description
udu++ is a C++20 library, with a command-line program, that reads units of
measurement from text, operates with them and converts values between them.
Units are defined at run time, in a database that programs can extend. It has a
strict grammar and exact arithmetic, and supports temperatures, logarithmic
units and dates.


%package        devel
Summary:        Development files for %{name}
License:        MIT
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains the header and the files for CMake and
pkg-config that are needed to develop applications that use %{name}.


%package        udunits2
Summary:        Replacement of udunits2 implemented by %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Provides:       udunits2 = %{udunits2_version}
Provides:       udunits2%{?_isa} = %{udunits2_version}
# It has the same library, with the same soname and binary interface, and the
# same program. The user chooses one of them, so it does not obsolete udunits2.
Conflicts:      udunits2%{?_isa}

%description    udunits2
The %{name}-udunits2 package contains a libudunits2 with the interface of
UDUNITS-2, implemented by udu++, and the program udunits2. It takes the place of
the package udunits2: existing programs use it without being compiled again.


%package        udunits2-devel
Summary:        Development files for %{name}-udunits2
# The headers are those of UDUNITS-2
License:        UCAR
Requires:       %{name}-udunits2%{?_isa} = %{version}-%{release}
Provides:       udunits2-devel = %{udunits2_version}
Provides:       udunits2-devel%{?_isa} = %{udunits2_version}
# The same files, in the same places
Conflicts:      udunits2-devel%{?_isa}

%description    udunits2-devel
The %{name}-udunits2-devel package contains the headers of UDUNITS-2, to compile
applications with the library of %{name}-udunits2. It takes the place of the
package udunits2-devel. The interface of version 1, udunits.h, is not available.


%prep
%autosetup


%conf
%cmake -DBUILD_SHARED_LIBS=ON -DUDUPP_UDUNITS2=ON


%build
%cmake_build


%install
%cmake_install
# Installed selectively with the macros
rm -r %{buildroot}%{_docdir}/%{name}
# Where the package udunits2-devel has them
mkdir %{buildroot}%{_includedir}/udunits2
mv %{buildroot}%{_includedir}/{converter,udunits2}.h \
    %{buildroot}%{_includedir}/udunits2
# The program has the options of the original one
ln -s udu %{buildroot}%{_bindir}/udunits2


%check
%ctest


%files
%license LICENSE COPYRIGHT
%doc README.md CHANGELOG.md data/DIFFERENCES.md
%doc docs/command-line.md docs/database.md docs/grammar.md
%{_bindir}/udu
%{_libdir}/lib%{name}.so.0.1
%{_libdir}/lib%{name}.so.%{version}
%{_datadir}/%{name}/

%files devel
%doc docs/guide.md
%{_includedir}/udu/
%{_libdir}/lib%{name}.so
%{_libdir}/cmake/%{name}/
%{_libdir}/pkgconfig/%{name}.pc

%files udunits2
%doc docs/udunits2.md
%{_bindir}/udunits2
%{_libdir}/libudunits2.so.0
%{_libdir}/libudunits2.so.0.1.0

%files udunits2-devel
%{_includedir}/udunits2/
%{_libdir}/libudunits2.so


%changelog
%autochangelog
