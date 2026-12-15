%global _configure ../configure --libdir=%{_libdir}

Name:		lis
Version:	2.2.0
Release:	%autorelease
Summary:	A library for solving linear equations and eigenvalue problems
License:	BSD-3-Clause
URL:		http://www.ssisc.org/lis/index.en.html
Source0:	http://www.ssisc.org/lis/dl/lis-%{version}.zip
Patch1:	0001-test.sh-use-build-dir-binaries-for-VPATH-builds.patch
Patch2:	0002-Skip-flaky-convergence-tests-on-non-x86_64-arches.patch
Patch3:	0003-Fix-C23-empty-paren-function-pointers-in-SAAMG.patch
ExcludeArch:	%{ix86}
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	chrpath
BuildRequires:	libtool
BuildRequires:	gcc
BuildRequires:	gcc-gfortran
BuildRequires:	make

%description
Lis, a Library of Iterative Solvers for linear systems, is a scalable parallel
library for solving systems of linear equations and standard eigenvalue
problems with real sparse matrices using iterative methods.

%package bin
Summary:	lis executables
Requires:	%{name} = %{version}-%{release}

%description bin
This package contains binaries shipped with the lis library.

%package devel
Summary:	Development headers and library for lis
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description devel
Lis, a Library of Iterative Solvers for linear systems, is a scalable parallel
library for solving systems of linear equations and standard eigenvalue
problems with real sparse matrices using iterative methods.

This package contains the development headers and library.

%package doc
Summary:	Developer documentation for lis
BuildArch:  noarch

%description doc
Lis, a Library of Iterative Solvers for linear systems, is a scalable parallel
library for solving systems of linear equations and standard eigenvalue
problems with real sparse matrices using iterative methods.

This package contains the developer documentation for lis.

%prep
%autosetup -p1

# Remove stale generated files shipped in the tarball (they contain x86-64
# settings, e.g. HAVE_QUADMATH_H, which break the build on arm64/s390x)
rm -f include/lis_config.h include/lisf.h

%build
export CFLAGS="${CFLAGS} -std=gnu23"
export CC=gcc
autoreconf -fvi -I m4

mkdir -p omp
pushd omp
%configure --disable-static --enable-shared \
    --enable-saamg \
    --disable-rpath
%make_build
popd

%check
# Upstream autotools test suite (serial; MPI/OpenCL disabled)
make check -C omp

%install
%make_install -C omp

# Get rid of RPATHs
# https://fedoraproject.org/wiki/Packaging:Guidelines#Beware_of_Rpath
chrpath --delete %{buildroot}%{_bindir}/*

# Get rid of .la file
find %{buildroot} -name "*.la" -delete

# .. and examples
rm -rf %{buildroot}%{_datadir}/examples

%files
%doc AUTHORS
%license COPYING
%{_libdir}/liblis.so.*

%files bin
%{_bindir}/esolve
%{_bindir}/esolver
%{_bindir}/gesolve
%{_bindir}/gesolver
%{_bindir}/hpcg_kernel
%{_bindir}/hpcg_spmvtest
%{_bindir}/lsolve
%{_bindir}/spmvtest1
%{_bindir}/spmvtest2
%{_bindir}/spmvtest2b
%{_bindir}/spmvtest3
%{_bindir}/spmvtest3b
%{_bindir}/spmvtest4
%{_bindir}/spmvtest5
%{_mandir}/man1/*

%files devel
%{_includedir}/*.h
%{_libdir}/liblis.so

%files doc
%doc doc/*.pdf
%license COPYING
%{_mandir}/man3/lis*.3*

%changelog
%autochangelog
