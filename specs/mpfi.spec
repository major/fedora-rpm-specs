%global giturl  https://gitlab.inria.fr/mpfi/mpfi

Name:           mpfi
Version:        1.5.5
Release:        %autorelease
Summary:        An interval arithmetic library based on MPFR

# Most files have an LGPL-2.1-or-later notice.  Exceptions:
# src/clears.c: LGPL-3.0-or-later
# src/inits.c: LGPL-3.0-or-later
# src/inits2.c: LGPL-3.0-or-later
License:        LGPL-3.0-or-later AND LGPL-2.1-or-later
URL:            https://perso.ens-lyon.fr/nathalie.revol/software.html
VCS:            git:%{giturl}.git
Source:         %{giturl}/-/archive/%{version}/%{name}-%{version}.tar.bz2

# See https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  gcc
BuildRequires:  libtool
BuildRequires:  make
BuildRequires:  mpfr-devel
BuildRequires:  gmp-devel

%description
MPFI is intended to be a portable library written in C for arbitrary precision
interval arithmetic with intervals represented using MPFR reliable
floating-point numbers.  It is based on the GNU MP library and on the MPFR
library and is part of the latter.  The purpose of an arbitrary precision
interval arithmetic is on the one hand to get "guaranteed" results, thanks to
interval computation, and on the other hand to obtain accurate results, thanks
to multiple precision arithmetic.  The MPFI library is built upon MPFR in
order to benefit from the correct roundings provided by MPFR.  Further
advantages of using MPFR are its portability and compliance with the IEEE 754
standard for floating-point arithmetic.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       gmp-devel%{?_isa}
Requires:       mpfr-devel%{?_isa}

# This can be removed when F47 reaches EOL
Obsoletes:      %{name}-static < 1.5.4-11
Provides:       %{name}-static = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for developing
applications that use %{name}.

%prep
%autosetup -p1

%conf
# Fix the pkgconfig file
sed -i 's/ -lmpfr -lgmp/\nLibs.private:&/' mpfi.pc.in

autoreconf -fi
%configure --disable-static

%build
%make_build

%install
%make_install

# Remove dir file in the info directory
rm -f $RPM_BUILD_ROOT%{_infodir}/dir

# Remove license files from doc
rm %{buildroot}%{_docdir}/mpfi/COPYING*

%check
make check

%files
%doc AUTHORS NEWS TODO
%license COPYING COPYING.LESSER
%{_libdir}/libmpfi.so.0{,.*}

%files devel
%{_includedir}/mpfi.h
%{_includedir}/mpfi_io.h
%{_infodir}/%{name}.info*
%{_libdir}/libmpfi.so
%{_libdir}/pkgconfig/mpfi.pc

%changelog
%autochangelog
