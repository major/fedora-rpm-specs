Name:           autotrace
Version:        0.31.14
Release:        %autorelease
Summary:        Utility for converting bitmaps to vector graphics
License:        GPL-2.0-or-later and LGPL-2.1-or-later
URL:            https://autotrace.sourceforge.net/
Source:	        https://github.com/%{name}/%{name}/archive/%{version}/%{name}-%{version}.tar.gz
# No ImageMagick in RHEL 8 and future releases
%if 0%{?rhel} < 8
BuildRequires:	ImageMagick-devel >= 7.0.1
%endif
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	gcc
BuildRequires:	gcc-c++
BuildRequires:	gettext-devel >= 0.19.8
BuildRequires:	glib2-devel >= 2.58
BuildRequires:	intltool
BuildRequires:	libpng-devel > 2:1.2
BuildRequires:	libstdc++-devel
BuildRequires:	libtiff-devel
BuildRequires:	libtool
BuildRequires:	make
BuildRequires:	procps-ng
BuildRequires:	pstoedit-devel >= 3.32.0


%description
AutoTrace is a program for converting bitmaps to vector graphics.

Supported input formats include BMP, TGA, PNM, PPM, and any format
supported by ImageMagick, whereas output can be produced in
Postscript, SVG, xfig, SWF, and others.


%package devel
Summary:        Header files for autotrace
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       pkgconfig
%if 0%{?rhel} < 8
Requires:       ImageMagick-devel
%endif
Requires:       pstoedit-devel


%description devel
This package contains header files and development libraries for autotrace.


%prep
%autosetup -p1


%build
autoreconf -ivf
%if 0%{?rhel} < 8
%configure --enable-magick-readers --disable-static
%else
%configure --without-magick --disable-static
%endif
%make_build


%install
%make_install
%find_lang %{name}


%check
make check


%files -f %{name}.lang
%license COPYING COPYING.LIB
%doc AUTHORS NEWS SECURITY.md README.md THANKS TODO
%{_bindir}/autotrace
%{_libdir}/*.so.*
%{_mandir}/man[^3]/*


%files devel
%{_libdir}/*.so
%{_libdir}/pkgconfig/autotrace.pc
%{_includedir}/autotrace/


%changelog
%autochangelog
