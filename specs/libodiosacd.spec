Name:           libodiosacd
Version:        25.4.1
Release:        %autorelease
Summary:        SACD decoder shared library

License:        GPL-3.0-or-later
URL:            https://tari.in/www/software/libodiosacd/
# Alpine mirrors the original upstream release tarball.
Source:         https://distfiles.alpinelinux.org/distfiles/v3.22/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  ninja-build

%description
The Odio SACD shared library is a decoding engine which takes a Super Audio CD
source and extracts a 24-bit high resolution wave file. It handles both DST and
DSD streams.

The library reads the following input:
- SACD image files (*.iso)
- Sony DSF files (*.dsf)
- Philips DSDIFF files (*.dff)

Supported output sample rates:
- 88.2kHz
- 176.4kHz

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -p1
chmod -x COPYING src/*.{c,h} src/*/*.{c,h}

%build
%cmake -DCMAKE_INSTALL_SO_NO_EXE:BOOL=OFF
%cmake_build

%install
%cmake_install

%files
%license COPYING
%doc README.md
%{_libdir}/%{name}.so.1
%{_libdir}/%{name}.so.1.*

%files devel
%{_includedir}/%{name}
%{_libdir}/%{name}.so
%{_libdir}/pkgconfig/%{name}.pc

%changelog
%autochangelog
