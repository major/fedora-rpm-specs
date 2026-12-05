%global soversion 1

Name:           simple-dftd3
Version:        1.7.0
Release:        %autorelease
Summary:        Library first implementation of the D3 dispersion correction
License:        LGPL-3.0-or-later
URL:            https://github.com/dftd3/simple-dftd3/
Source0:        https://github.com/dftd3/simple-dftd3/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  gcc-gfortran
BuildRequires:  cmake
BuildRequires:  cmake(mctc-lib)
BuildRequires:  cmake(mstore)
BuildRequires:  cmake(toml-f)

%description
A library first implementation of the DFT-D3 dispersion correction, usable via
the command line interface of the s-dftd3 executable, in Fortran via the dftd3
module, with the C interface by including the dftd3.h header, or in Python by
using the dftd3 module. Additionally, the geometric counter-poise correction is
available to correct for basis set superposition errors and construct composite
electronic structure methods of the 3c family.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       cmake(mctc-lib)

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -p1

%conf
%cmake \
  -DSDFTD3_WITH_OpenMP:BOOL=ON \
  -DSDFTD3_WITH_TESTS:BOOL=ON \
  -DSDFTD3_INSTALL_FMODDIR:PATH=%{_fmoddir}/s-dftd3

%build
%cmake_build

%install
%cmake_install

%check
%ctest

%files
%license %{_licensedir}/s-dftd3/COPYING
%license %{_licensedir}/s-dftd3/COPYING.LESSER
%doc README.md
%{_bindir}/s-dftd3
%{_libdir}/libs-dftd3.so.%{soversion}{,.*}

%files devel
%{_fmoddir}/s-dftd3/
%{_includedir}/dftd3.h
%{_includedir}/s-dftd3.h
%{_libdir}/cmake/s-dftd3/
%{_libdir}/pkgconfig/s-dftd3.pc
%{_libdir}/libs-dftd3.so


%changelog
%autochangelog
