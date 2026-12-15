Name:           getdp
# TODO: Enablee building with gmsh support as soon as getdp does not require private gmsh api anymore
Version:        4.0.0
Release:        %autorelease
Summary:        General Environment for the Treatment of Discrete Problems

License:        GPL-2.0-or-later
URL:            http://www.geuz.org/getdp/
Source0:        http://www.geuz.org/getdp/src/%{name}-%{version}-source.tgz

# Fix build with Python 3.16 (rhbz#2578243)
Patch:          getdp_py316.patch
# Only run the tutorial tests when Gmsh support is enabled: without it,
# getdp cannot read the .msh files the tests generate
Patch:          getdp_ctest_gmsh.patch

# https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

BuildRequires:  cmake
BuildRequires:  gcc-c++ gcc-gfortran
BuildRequires:  arpack-devel
BuildRequires:  gsl-devel
BuildRequires:  flexiblas-devel
BuildRequires:  python3-devel
BuildRequires:  petsc-devel
BuildRequires:  SuperLU-devel
BuildRequires:  libX11-devel
BuildRequires:  metis-devel
BuildRequires:  hdf5-devel
BuildRequires:  tetgen-devel

# GPLv3+, some fortran files in contrib/pewe, some git version
Provides:       bundled(pewe)

%description
GetDP is an open source finite element solver using mixed elements to
discretize de Rham-type complexes in one, two and three dimensions. The main
feature of GetDP is the closeness between the input data defining discrete
problems (written by the user in ASCII data files) and the symbolic mathematical
expressions of these problems.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.


%prep
%autosetup -p1 -n %{name}-%{version}-source

# remove bundled libs
find contrib/ -mindepth 1 -maxdepth 1 -type d -not \( -name pewe \) -prune -exec rm -vrf {} ';'

# fix lib -> lib64 for petsc detection
sed -i 's|${ENV_PETSC_ARCH}/lib|${ENV_PETSC_ARCH}/%_lib|g' CMakeLists.txt

# set blas in bundled lib
sed -i 's|-llapack -lblas|-lflexiblas|' contrib/pewe/fortran/Makefile


%build
%cmake \
    -DBLAS_LAPACK_LIBRARIES="-lflexiblas" \
    -DENABLE_MULTIHARMONIC=ON  \
    -DENABLE_NX=OFF            \
    -DENABLE_OPENMP=ON         \
    -DENABLE_RPATH=OFF         \
    -DENABLE_SLEPC=OFF         \
    -DENABLE_SPARSKIT=OFF      \
    -DENABLE_SYSTEM_CONTRIB=ON \
    -DENABLE_BUILD_SHARED=ON   \
    -DENABLE_BUILD_DYNAMIC=ON
%cmake_build


%install
%cmake_install

# remove auto-installed docs
rm -rf %{buildroot}%{_datadir}/doc/%{name}


%check
LD_LIBRARY_PATH="%{_vpath_builddir}" %ctest


%files
%license LICENSE.txt CREDITS.txt
%{_bindir}/%{name}
%{_libdir}/libgetdp.so.4.0
%{_libdir}/libgetdp.so.4.0.0
%{_mandir}/man1/%{name}.1*

%files devel
%{_includedir}/%{name}.h
%{_libdir}/libgetdp.so

%changelog
%autochangelog
