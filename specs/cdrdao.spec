%if 0%{?rhel} >= 9
%bcond_with gconf
%else
%bcond_without gconf
%endif

Summary:   Writes audio CD-Rs in disk-at-once (DAO) mode
Name:      cdrdao
Version:   1.2.6
Release:   %autorelease
# Automatically converted from old format: GPLv2+ - review is highly recommended.
License:   GPL-2.0-or-later
URL:       http://cdrdao.sourceforge.net/
Source0:   http://prdownloads.sourceforge.net/%{name}/%{name}-%{version}.tar.bz2
BuildRequires:  gcc-c++
BuildRequires:  gcc
BuildRequires:  gtkmm3.0-devel
BuildRequires:  libsigc++20-devel
BuildRequires:  libvorbis-devel >= 1.0
BuildRequires:  libao-devel
BuildRequires:  libmad-devel
BuildRequires:  lame-devel
BuildRequires:  shared-mime-info
#requirements to rebuild autotools
BuildRequires:  autoconf
%if %{with gconf}
BuildRequires:  GConf2-devel
%endif
BuildRequires: make

# Only exclude s390
ExcludeArch: s390 s390x


%description
Cdrdao records audio CD-Rs in disk-at-once (DAO) mode, based on a
textual description of the CD contents. Recording in DAO mode writes
the complete disc (lead-in, one or more tracks, and lead-out) in a
single step. DAO allows full control over the length and the contents
of pre-gaps, the pause areas between tracks.

%package gcdmaster
Summary:   GTK+ graphical frontend for cdrdao
# Re-introduced as a sub-package so that cdrdao (a K3b dependency)
# does not drag in the GTK-based gcdmaster app on minimal systems.
Requires:  cdrdao = %{version}-%{release}

%description gcdmaster
Gcdmaster is a GTK+ graphical frontend for cdrdao. It provides a
simple point-and-click interface for authoring and burning audio CD-Rs
in disk-at-once (DAO) mode.


%prep
%autosetup -p 1
# convert CREDITS to UTF-8 to silent rpmlint
iconv -f ISO-8859-1 -t UTF-8 CREDITS > CREDITS.utf8
mv CREDITS.utf8 CREDITS


%build
#run autoreconf to support aarch64
#not needed when upstream moves to  new automake
autoreconf -v -f -i -I.
%configure \
        --without-xdao \
        --without-scglib \
        --with-ogg-support \
        --with-mp3-support \
        --with-lame

%make_build


%check
make check


%install
%make_install
find $RPM_BUILD_ROOT -type f -name "*.la" -exec rm -f {} ';'

# rhbz#2300235
# Generate the MIME database in a scratch dir so the derived
# /usr/share/mime/application/x-toc.xml (built from
# /usr/share/mime/packages/gcdmaster.xml by update-mime-database) is
# shipped and owned by this package instead of being left unowned.
# Only x-toc.xml is installed: the rest of the generated database
# (mime.cache, globs, treemagic, x-cue.xml, ...) is owned by
# shared-mime-info and must not be installed here.
mimetmp=$(mktemp -d)
cp -a $RPM_BUILD_ROOT%{_datadir}/mime/packages $mimetmp
update-mime-database $mimetmp
install -D -m 0644 $mimetmp/application/x-toc.xml \
        $RPM_BUILD_ROOT%{_datadir}/mime/application/x-toc.xml
rm -rf $mimetmp


%files
%doc AUTHORS README CREDITS ChangeLog
%license COPYING
%{_bindir}/cdrdao
%{_bindir}/*toc*
%{_datadir}/cdrdao
# Only x-toc is cdrdao-specific; x-cue is already owned by shared-mime-info.
%{_datadir}/mime/application/x-toc.xml
%{_mandir}/*/cdrdao*
%{_mandir}/*/cue2toc*
%{_mandir}/*/toc2cue*
%{_mandir}/*/toc2cddb*

%files gcdmaster
%{_bindir}/gcdmaster
%dir %{_datadir}/gcdmaster/
%dir %{_datadir}/gcdmaster/glade/
%dir %{_datadir}/application-registry/
%{_datadir}/gcdmaster/glade/P*.glade
%{_datadir}/applications/gcdmaster.desktop
%{_datadir}/application-registry/gcdmaster.applications
%{_datadir}/glib-2.0/schemas/org.gnome.gcdmaster.gschema.xml
%{_datadir}/mime-info/gcdmaster.keys
%{_datadir}/mime-info/gcdmaster.mime
%{_datadir}/mime/packages/gcdmaster.xml
%{_datadir}/pixmaps/gcdmaster*.png
%{_mandir}/*/gcdmaster*

%changelog
%autochangelog
