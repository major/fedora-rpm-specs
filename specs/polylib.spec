%global giturl  https://github.com/vincentloechner/polylib

Name:           polylib
Version:        6.01
Release:        %autorelease
Summary:        Operations on unions of rational polyhedra of any dimension

License:        MIT
URL:            https://icps.u-strasbg.fr/polylib/
VCS:            git:%{giturl}.git
Source:         %{giturl}/archive/v%{version}/%{name}-%{version}.tar.gz
# Patch from the cohomCalg maintainers to fix several memory issues, mostly
# NULL pointer dereferences and memory leaks
Patch:          %{name}-memory-issues.patch

# See https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  gcc
BuildRequires:  libtool
BuildRequires:  make
BuildRequires:  pkgconfig(gmp)

%description
The Polyhedral Library (PolyLib for short) operates on objects made up of
unions of rational polyhedra of any dimension.  It was first developed by
Doran Wilde at IRISA, in Rennes, France, in connection with the ALPHA project.
The first version (1.1) manipulates non parameterized unions of polyhedra
through the following operations: intersection, difference, union, convex
hull, simplify, image and preimage, plus some input and output functions.  The
polyhedra are computed in their dual implicit and Minkowski representations,
in homogeneous spaces.

Version 2 of the PolyLib included parameterized vertices computation.
PolyLib3.14 includes Ehrhart polynomials computation by interpolation, which
permits counting the number of integer points contained in a parameterized
polyhedron.  PolyLib4 included the GNU MP library (as a compilation option)
and 64 bits computations, in order to avoid integer overflows.  PolyLib5 is a
merge of Strasbourg, Rennes and BYU Polylib.  PolyLib6 includes full LBL
manipulation functions (replaces the Z-polyhedra implementation).

%package        devel
Summary:        Development files for polylib
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
Library links and header files for developing applications that use %{name}.

%package        tools
Summary:        Command line tools to access polylib functionality
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    tools
Command line tools to access polylib functionality.

%prep
%autosetup -p1

# Ensure the bundled cln is not used
rm -fr cln

%conf
autoreconf -fi .
%configure --disable-static

%build
# Build the binary
%make_build

%install
%make_install

# Fix the pkgconfig file
sed -e 's/^Requires:.*/&gmp/;s/ -lpthread/\nLibs.private:&/' \
    -i %{buildroot}%{_libdir}/pkgconfig/polylibgmp.pc

%check
make check

%files
%doc AUTHORS ChangeLog
%license COPYING
%{_libdir}/libpolylib32.so.10{,.*}
%{_libdir}/libpolylib64.so.10{,.*}
%{_libdir}/libpolylibgmp.so.10{,.*}

%files devel
%{_includedir}/%{name}/
%{_libdir}/libpolylib32.so
%{_libdir}/libpolylib64.so
%{_libdir}/libpolylibgmp.so
%{_libdir}/pkgconfig/polylibgmp.pc

%files tools
%{_bindir}/c2p
%{_bindir}/disjoint_union_*
%{_bindir}/ehrhart_*
%{_bindir}/findv
%{_bindir}/pp32
%{_bindir}/pp64
%{_bindir}/ppgmp
%{_bindir}/r2p
%{_bindir}/testehrhart*

%changelog
%autochangelog
