# gforth opens its C binding libraries in %%{_libdir}/gforth with libltdl,
# which reads the name of the shared object from the .la file.
%global __brp_remove_la_files %{nil}
# The C binding libraries are private modules and not a public ABI.
%global __provides_exclude_from ^%{_libdir}/gforth/
%global __requires_exclude ^libgf([^o]|o[^r]).*\.so

Name:           gforth
Version:        1.0.2
Release:        %autorelease
Summary:        Fast and portable implementation of the Forth language

# The manual is GFDL-1.3-no-invariants-or-later.
# engine/dblsub.c is LGPL-3.0-or-later.
# engine/longlong.h is LGPL-2.1-or-later.
License:        GPL-3.0-or-later AND LGPL-3.0-or-later AND LGPL-2.1-or-later AND GFDL-1.3-no-invariants-or-later
URL:            https://gforth.org/
Source:         https://ftp.gnu.org/gnu/gforth/gforth-%{version}.tar.xz
BuildRequires:  emacs-nox
BuildRequires:  gcc
BuildRequires:  libffi-devel
BuildRequires:  libtool
BuildRequires:  libtool-ltdl-devel
BuildRequires:  m4
BuildRequires:  make
BuildRequires:  texinfo
Requires:       emacs-filesystem
Recommends:     gcc
Recommends:     libtool

%description
Gforth is the Forth implementation of the GNU project. It provides the
features of the ANS Forth (Forth-94) and Forth-2012 standards. It works
nicely with the Emacs editor, offers input completion and history,
backtraces, a decompiler and a powerful locals facility, and it comes
with a manual.

%package devel
Summary:        Development files for embedding Gforth in C programs
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
This package contains the header file and the libraries that are needed
to embed the Gforth engines in C programs.


%prep
%autosetup -p1
sed -i '1s|^#! */usr/local/.*|#! %{_bindir}/gforth|' filedump.fs httpd.fs


%build
%configure \
    --without-minos2 \
    --with-lispdir=%{_emacs_sitelispdir} \
    --with-elispstartdir=%{_emacs_sitestartdir}
# A parallel build assembles engine/*.S files while gcc still writes them.
# The Makefile then silently builds a slower variant of the engine.
%make_build -j1


%install
# envos.fs records CFLAGS and LDFLAGS, and gforth passes them to gcc when
# a Forth program declares a C binding at run time. The -specs files belong
# to redhat-rpm-config, which is not installed on the systems of users.
# make rebuilds all images and binding libraries during the installation if
# envos.fs has a newer modification time.
cp -p envos.fs envos.fs.orig
sed -i 's| -specs=[^ "]*||g' envos.fs
touch -r envos.fs.orig envos.fs
# The Makefile does not prepend DESTDIR to a lispdir set with --with-lispdir.
%make_install lispdir=%{buildroot}%{_emacs_sitelispdir}
rm -f %{buildroot}%{_infodir}/dir
find %{buildroot} -name TAGS -delete
find %{buildroot} -name '*.a' -delete
rm %{buildroot}%{_libdir}/libgforth*.la
# The freetype-gl headers are only used by the MINOS2 libraries.
rm -r %{buildroot}%{_includedir}/freetype-gl %{buildroot}%{_includedir}/wayland
chmod 0755 %{buildroot}%{_datadir}/gforth/%{version}/{filedump,httpd,sieve}.fs


%check
make check


%files
%license COPYING COPYING.DOC COPYING.LIB
%doc README.md README.vmgen NEWS.md NEWS.vmgen AUTHORS BUGS ChangeLog
%{_bindir}/*
%{_infodir}/*
%{_datadir}/gforth
%{_libdir}/gforth
%{_libdir}/libgforth*.so.0*
%{_includedir}/gforth
%{_mandir}/man1/*
%{_emacs_sitelispdir}/gforth.el*
%{_emacs_sitestartdir}/start-gforth.el

%files devel
%{_includedir}/gforth.h
%{_libdir}/libgforth*.so


%changelog
%autochangelog
