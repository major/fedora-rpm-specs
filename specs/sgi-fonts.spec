# X core fonts go where xorg-x11-fonts puts them, outside of fontconfig's
# search path, so the families below are not listed twice
%global x11fontdir %{_datadir}/X11/fonts/sgi
%global catalogue  %{_sysconfdir}/X11/fontpath.d

Name:           sgi-fonts
Version:        1.0
Release:        %autorelease
Summary:        Bitmap fonts from Silicon Graphics

# Upstream ships no license text. SGI's own spec file (packaged as
# documentation) and the header of its source RPM declare "Copyright: X/MIT".
# COPYING is the MIT text openSUSE added to its package of these fonts
# (bnc#752246).
License:        MIT
URL:            https://web.archive.org/web/20010502232958/http://oss.sgi.com/projects/sgilinux-combined/
# SGI released these fonts only as a source RPM, in SGI ProPack 1.4 for Linux.
# SGI's download servers are gone; this is the copy the FreeBSD project keeps
# for its x11-fonts/sgifonts port.
Source0:        http://distcache.FreeBSD.org/ports-distfiles/sgi-fonts-%{version}-1.src.rpm
Source1:        COPYING
# Workaround for fonttosfnt giving the last glyph of a font the advance width
# of the glyph before it; upstream fix in
# https://gitlab.freedesktop.org/xorg/app/fonttosfnt/-/merge_requests/30
Source2:        sgi-fonts-fix-advance.py
Source11:       66-sgi-screen-fonts.conf
Source12:       66-sgi-iris-fonts.conf
Source13:       66-sgi-type-fonts.conf
Source14:       66-sgi-international-fonts.conf
Source15:       66-sgi-rock-fonts.conf
Source16:       66-sgi-haeberli-fonts.conf
Source17:       66-sgi-haebfix-fonts.conf
# Set the FOUNDRY property to "SGI" in the fonts that leave it empty. The
# font names are left alone, so the entries in fonts.alias still resolve.
# From openSUSE's sgi-bitmap-fonts package (SUSE bug 24908).
Patch0:         sgi-fonts-1.0-foundry.patch

BuildArch:      noarch
BuildRequires:  bdftopcf
BuildRequires:  bsdtar
BuildRequires:  fonttosfnt
BuildRequires:  mkfontdir
BuildRequires:  python3-fonttools

%global foundry           SGI
%global fontlicense       MIT
%global fontlicenses      COPYING
# SGI's spec file carries the only upstream license statement
%global fontdocs          sgi-fonts.spec
%global fontdocsex        %{fontlicenses}

%global common_description %{expand:
A set of bitmap screen fonts that Silicon Graphics released as part of SGI
ProPack for Linux.}

%global fontfamily1       Screen
%global fontsummary1      Screen, a fixed-width bitmap font family from Silicon Graphics
%global fonts1            Scr*.otb
%global fontconfs1        %{SOURCE11}
%global fontdescription1  %{expand:%{common_description}

Screen is a fixed-width family designed by Rob Myers and Ivan Bach. It comes in
medium and bold weights, at every size from 7 to 16 pixels and at 18 pixels.}

%global fontfamily2       Iris
%global fontsummary2      Iris, a fixed-width bitmap font family from Silicon Graphics
%global fonts2            iris*.otb
%global fontconfs2        %{SOURCE12}
%global fontdescription2  %{expand:%{common_description}

Iris is a fixed-width family, at 10, 12 and 13 pixels.}

%global fontfamily3       Type
%global fontsummary3      Type, a fixed-width bitmap font from Silicon Graphics
%global fonts3            type13.otb
%global fontconfs3        %{SOURCE13}
%global fontdescription3  %{expand:%{common_description}

Type is a fixed-width font, at 13 pixels.}

%global fontfamily4       International
%global fontsummary4      International, a fixed-width bitmap font from Silicon Graphics
%global fonts4            intl15.otb
%global fontconfs4        %{SOURCE14}
%global fontdescription4  %{expand:%{common_description}

International is a fixed-width font, at 15 pixels.}

%global fontfamily5       Rock
%global fontsummary5      Rock, a proportional bitmap font family from Silicon Graphics
%global fonts5            rock*.otb
%global fontconfs5        %{SOURCE15}
%global fontdescription5  %{expand:%{common_description}

Rock is a proportional sans-serif family, at 12, 18, 24 and 36 pixels.}

%global fontfamily6       Haeberli
%global fontsummary6      Haeberli, a proportional bitmap font family from Silicon Graphics
%global fonts6            haeberli*.otb
%global fontconfs6        %{SOURCE16}
%global fontdescription6  %{expand:%{common_description}

Haeberli is a proportional sans-serif family, at 12, 24 and 36 pixels.}

%global fontfamily7       Haebfix
%global fontsummary7      Haebfix, a fixed-width bitmap font from Silicon Graphics
%global fonts7            haebfix15.otb
%global fontconfs7        %{SOURCE17}
%global fontdescription7  %{expand:%{common_description}

Haebfix is the fixed-width companion of Haeberli, at 15 pixels.}

%description
%wordwrap -v common_description

%fontpkg -a

%fontmetapkg

%package        legacy-x11
Summary:        Bitmap fonts from Silicon Graphics for the X11 core font system

%description    legacy-x11
A set of bitmap screen fonts that Silicon Graphics released as part of SGI
ProPack for Linux.

This package provides all of the fonts in PCF format, for applications that
use the X11 core font system, such as xterm or Motif programs. Besides the
Screen, Iris, Type, International, Rock, Haeberli and Haebfix families, it
includes the all-blank Space font and the short font names that SGI defined,
such as screen15, iris12 or rock18.

%prep
%setup -q -c -T
# The source RPM wraps a plain tar archive, misnamed as .tar.gz
bsdtar -xOf %{SOURCE0} sgi-fonts.tar.gz | tar -x
chmod -R u+w .
%patch -P 0 -p1 -d sgi-fonts
cp -p %{SOURCE1} .

%build
bdfdir=sgi-fonts/sgi

# PCF, for the X core font system
for bdf in $bdfdir/*.bdf; do
  bdftopcf -o "${bdf%.bdf}.pcf" "$bdf"
done
gzip -9n $bdfdir/*.pcf

# OpenType bitmap, for fontconfig clients. Each size gets a file of its own
# rather than being a strike of one font per style: HarfBuzz takes advance
# widths from the single hmtx table of a font, which cannot be right for
# several strikes when widths do not scale with the size, as is the case here.
# The all-blank Space font is left out, it is of no use to fontconfig clients.
for bdf in $bdfdir/*.bdf; do
  name=$(basename "$bdf" .bdf)
  if [ "$name" != space10 ]; then
    fonttosfnt -b -c -g 2 -m 2 -o "$name.otb" "$bdf"
    python3 %{SOURCE2} "$name.otb" "$bdf"
  fi
done

%fontbuild -a

%install
%fontinstall -a

install -d %{buildroot}%{x11fontdir} %{buildroot}%{catalogue}
install -p -m 0644 sgi-fonts/sgi/*.pcf.gz sgi-fonts/sgi/fonts.alias \
  %{buildroot}%{x11fontdir}/
mkfontdir %{buildroot}%{x11fontdir}
ln -sr %{buildroot}%{x11fontdir} \
  "%{buildroot}%{catalogue}/%{name}-legacy-x11:unscaled"

%check
%fontcheck -a

# Every BDF must end up in the X font directory
test "$(head -n 1 %{buildroot}%{x11fontdir}/fonts.dir)" -eq 36

%fontfiles -a

%files legacy-x11
%license COPYING
%doc sgi-fonts.spec
%{x11fontdir}/
%{catalogue}/%{name}-legacy-x11:unscaled

%changelog
%autochangelog
