Name:		libmikmod
Version:	3.3.18
Release:	%autorelease
Summary:	A MOD music file player library

License:	LGPL-2.0-or-later AND MIT
URL:		https://mikmod.sourceforge.net
Source:		https://downloads.sourceforge.net/mikmod/libmikmod-%{version}.tar.gz

Patch:		libmikmod-multilib.patch

BuildRequires:	cmake
BuildRequires:	gcc
BuildRequires:	alsa-lib-devel
BuildRequires:	pulseaudio-libs-devel
BuildRequires:	texinfo

%description
libmikmod is a library used by the mikmod MOD music file player for
UNIX-like systems. Supported file formats include MOD, STM, S3M, MTM,
XM, ULT and IT.

%package devel
Summary:	Header files and documentation for compiling mikmod applications
Provides:	mikmod-devel = %{version}-%{release}
Requires:	%{name}%{?_isa} = %{version}-%{release}
Requires:	pulseaudio-libs-devel%{?_isa}

%description devel
This package includes the header files you will need to compile
applications for mikmod.

%prep
%autosetup -p1
# lets keep historically built libmikmod without -ffast-math
sed -i '/LIST(APPEND COMPILER_FLAGS_TO_CHECK "-ffast-math")/d' CMakeLists.txt

%if 0%{?rhel} && 0%{?rhel} < 10
%build
%else
%conf
%endif
%cmake \
	-DENABLE_DL=ON \
	-DENABLE_ALSA=ON \
	-DENABLE_SIMD=OFF \
	-DENABLE_SHARED=ON \
	-DENABLE_STATIC=OFF

%if ! (0%{?rhel} && 0%{?rhel} < 10)
%build
%endif
%cmake_build

%install
%cmake_install

%files
%license COPYING.LIB COPYING.LESSER
%doc AUTHORS NEWS README TODO docs/mikmod.html
%{_libdir}/libmikmod.so.3{,.*}

%files devel
%{_bindir}/%{name}-config
%{_libdir}/%{name}.so
%{_libdir}/pkgconfig/%{name}.pc
%{_datadir}/aclocal/%{name}.m4
%{_includedir}/mikmod.h
%{_infodir}/mikmod.info*
%{_mandir}/man1/%{name}-config*

%changelog
%autochangelog
