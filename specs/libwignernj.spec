%ifarch %{ix86} x86_64
%global quad 1
%else
%global quad 0
%endif

Name:           libwignernj
Version:        0.9.0
Release:        1%{?dist}
Summary:        Exact Wignernj 3j/6j/9j symbols and related coefficients via prime factorization
License:        BSD-3-Clause
URL:            https://github.com/susilehtola/libwignernj
Source0:        https://github.com/susilehtola/libwignernj/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  gcc-gfortran
BuildRequires:  mpfr-devel
BuildRequires:  ninja-build
BuildRequires:  pkgconfig
BuildRequires:  python3-devel
# tools/install_python_metadata.py needs tomllib, which is stdlib only in
# Python 3.11+; EL9 (Python 3.9) falls back to the tomli backport
%if 0%{?rhel} && 0%{?rhel} < 10
BuildRequires:  python3-tomli
%endif
%if %{quad}
BuildRequires:  libquadmath-devel
%endif
# %%check
BuildRequires:  python3-pytest


%global _description %{expand:
libwignernj is a C99 library for the exact evaluation of Wignernj 3j, 6j and
9j symbols, Clebsch-Gordan coefficients, Racah W coefficients, Fano X
coefficients, and Gaunt coefficients (over both complex and real spherical
harmonics) using the prime-factorization scheme of Johansson and Forssen.
All intermediate arithmetic is exact integer arithmetic; floating-point
conversion happens only at the final step, so the returned values are
correct to the last representable bit of the chosen output type: float,
double, long double, IEEE 754 binary128 (via libquadmath), or, through
the optional GNU MPFR back-end, arbitrary precision.  Bindings are
provided for C, C++11 (header-only), Fortran 90 (iso_c_binding) and
Python 3.}

%description %_description

%package devel
Summary:        Development files for libwignernj
Requires:       libwignernj%{?_isa} = %{version}-%{release}
Requires:       libwignernj-fortran%{?_isa} = %{version}-%{release}
Requires:       mpfr-devel%{?_isa}
%if %{quad}
Requires:       libquadmath-devel%{?_isa}
%endif
Requires:       libstdc++-devel%{?_isa}
Requires:       gcc-gfortran%{?_isa}

%description devel
C and C++ headers, pkg-config file, and CMake package configuration for
building applications that link against libwignernj.  Includes the
header-only C++11 wrapper (wignernj.hpp), the optional MPFR
arbitrary-precision header (wignernj_mpfr.h), and the optional libquadmath
IEEE 754 binary128 header (wignernj_quadmath.h). Also includes the
Fortran module (.mod) files needed to compile programs against the
Fortran 90 bindings of libwignernj.

%package fortran
Summary:        Fortran 90 bindings for libwignernj
Requires:       libwignernj%{?_isa} = %{version}-%{release}

%description fortran
Fortran 90 binding for libwignernj using the iso_c_binding intrinsic
module.  Provides real-valued wrappers (w3j, w6j, w9j, wcg, wracahw,
wfanox, wgaunt, wgaunt_real) as well as raw bind(c) interfaces in
single, double, long-double, and IEEE 754 binary128 (via libquadmath)
precisions.

%package -n python3-wignernj
Summary:        Python 3 bindings for libwignernj
%{?python_provide:%python_provide python3-wignernj}
Requires:      libwignernj%{?_isa} = %{version}-%{release}

%description -n python3-wignernj
Python 3 binding for libwignernj as a CPython extension dynamically
linked to libwignernj.so. Functions accept integer, float, or
fractions.Fraction arguments and dispatch to the appropriate C
precision through the precision='float'|'double'|'longdouble' keyword.

%package doc
Summary:        Documentation for libwignernj
BuildArch:      noarch

%description doc
The reference manual (Markdown) for libwignernj.

%prep
%setup -q

%build
quadmath=""
%if %{quad}
# quadmath not available on these architectures
quadmath="-DWIGNERNJ_BUILD_QUADMATH:BOOL=ON"
%endif
%cmake \
    -GNinja \
    -DWIGNERNJ_BUILD_FORTRAN:BOOL=ON \
    -DWIGNERNJ_BUILD_MPFR:BOOL=ON \
    -DWIGNERNJ_BUILD_PYTHON:BOOL=ON \
    -DWIGNERNJ_BUILD_TESTS:BOOL=ON \
    -DWIGNERNJ_BUILD_CXX_TESTS:BOOL=ON \
    -DWIGNERNJ_BUILD_EXAMPLES:BOOL=ON \
    -DWIGNERNJ_INSTALL_MODDIR:STRING=%{_fmoddir} $quadmath
%cmake_build

%install
%cmake_install
%py_byte_compile %{python3} %{buildroot}%{python3_sitearch}/wignernj

%check
%ctest
# Run the more comprehensive Python test suite, pointing pytest at the
# Python module and shared library that %%install just placed in the
# buildroot (the system locations are not yet populated).
export PYTHONPATH=%{buildroot}%{python3_sitearch}
export LD_LIBRARY_PATH=%{buildroot}%{_libdir}
%pytest tests/python/

%files -n libwignernj
%license LICENSE
%doc README.md
%{_libdir}/libwignernj.so.0
%{_libdir}/libwignernj.so.0.*

%files devel
%{_includedir}/wignernj.h
%{_includedir}/wignernj.hpp
%{_includedir}/wignernj_mpfr.h
%if %{quad}
%{_includedir}/wignernj_quadmath.h
%{_includedir}/wignernj_quadmath.hpp
%endif
%{_libdir}/libwignernj.so
%{_libdir}/libwignernj_f03.so
%{_libdir}/cmake/wignernj/
%{_libdir}/pkgconfig/libwignernj.pc
%{_libdir}/pkgconfig/libwignernj_f03.pc
%{_fmoddir}/wignernj.mod

%files fortran
%license LICENSE
%{_libdir}/libwignernj_f03.so.0{,.*}

%files -n python3-wignernj
%license LICENSE
%doc README.md
%{python3_sitearch}/wignernj/
%{python3_sitearch}/wignernj-%{version}.dist-info/

%files doc
%license LICENSE
%doc docs/reference.md
%doc docs/optimization_notes.md

%changelog
* Fri Dec 25 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.9.0-1
- Update to 0.9.0.

* Fri Dec 25 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.8.1-1
- Update to 0.8.1.

* Fri Jul 24 2026 Python Maint <python-maint@redhat.com> - 0.8.0-2
- Rebuilt for Python 3.15.0b4 ABI change

* Fri Jul 24 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.8.0-1
- Update to 0.8.0.

* Fri Jul 24 2026 Python Maint <python-maint@redhat.com> - 0.7.0-7
- Rebuilt for Python 3.15.0b4 ABI change

* Thu Jul 23 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.7.0-6
- Fix gating on BR: libquadmath-devel.

* Thu Jul 23 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.7.0-5
- Install the Fortran modules into %%{_fmoddir} via CMake instead of moving
  them after the fact, fixing the non-existent include directory in the
  exported wignernj::wignernj_f03 target and in libwignernj_f03.pc.

* Wed Jul 22 2026 Python Maint <python-maint@redhat.com> - 0.7.0-4
- Rebuilt for Python 3.15.0b4 ABI change

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.7.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 24 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.7.0-2
- Fix x86_64 architecture typo that disabled quadmath (binary128) support.

* Thu Jun 11 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.7.0-1
- Update to 0.7.0.

* Wed Jun 03 2026 Python Maint <python-maint@redhat.com> - 0.6.1-2
- Rebuilt for Python 3.15

* Tue May 26 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.6.1-1
- Update to 0.6.1.
- Review fixes.

* Thu May 14 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.6.0-1
- Update to 0.6.0 with review cleanups to the spec.

* Thu May 7 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.5.0-1
- Update to 0.5.0.

* Wed May 6 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.4.0-1
- Update to 0.4.0.

* Wed May 6 2026 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.3.0-1
- First release.
