# The version of MuseScore itself
%global musescore_ver             4.7.8
%global musescore_maj             %{gsub %musescore_ver ^(%d*%.%d*)%..*$ %1}
%global giturl                    https://github.com/musescore/MuseScore
# current dies in debuginfo exceed the distro wide 50000000 and the x86_64 110000000
%global _dwz_max_die_limit             200000000
%global _dwz_max_die_limit_x86_64      200000000

# Font versions.  Use otfinfo -v to extract these values.
# Most are in the fonts directory.  Exceptions:
# - src/framework/ui/data/MusescoreIcon.ttf
# - share/sound/SF_VERSION
# IMPORTANT: Change every release number
# - Reset to 1 if the version changed
# - Increase by 1 otherwise
%global mscore_font_ver           2.003
%global mscore_font_rel           50%{?dist}
%global mscoretext_font_ver       1.0
%global mscoretext_font_rel       50%{?dist}
%global musescoreicon_font_ver    1.0
%global musescoreicon_font_rel    50%{?dist}
%global mscorebc_font_ver         1.0
%global mscorebc_font_rel         50%{?dist}
%global mscoretabulature_font_ver 001.000
%global mscoretabulature_font_rel 50%{?dist}
%global musejazz_font_ver         1.0
%global musejazz_font_rel         50%{?dist}
%global gootville_font_ver        1.3
%global gootville_font_rel        50%{?dist}
%global gootville_text_font_ver   1.2
%global gootville_text_font_rel   50%{?dist}
%global soundfont_ver             0.2.0
%global soundfont_rel             50%{?dist}

Name:           musescore
Summary:        Music Composition & Notation Software
Version:        %{musescore_ver}
# IMPORTANT: Change all the release numbers above, too!
Release:        1%{?dist}

# The MuseScore project itself is GPL-3.0-only WITH Font-exception-2.0.  Other
# licenses in play:
# GPL-2.0-or-later
# - thirdparty/beatroot
# (GPL-2.0-only OR GPL-3.0-only)
# - thirdparty/KDDockWidgets
# GPL-3.0-or-later:
# - share/plugins/courtesy_accidentals/
# - share/plugins/intervals/
# - share/plugins/tuning/
# - share/plugins/tuning_modal/
# LGPL-3.0-only
# - share/wallpapers/paper5.png
# LGPL-2.1-or-later
# - thirdparty/fluidsynth
# - thirdparty/rtf2html
# MIT
# - thirdparty/intervaltree
# - src/framework/audio/thirdparty/fluidsynth/fluidsynth-2.3.3/src/bindings/fluid_rtkit.{c,h}
# - src/framework/global/thirdparty/kors_async/LICENSE
# - src/framework/global/thirdparty/kors_logger/LICENSE
# - src/framework/global/thirdparty/kors_modularity/LICENSE
# - src/framework/global/thirdparty/kors_msgpack/LICENSE
# - src/framework/global/thirdparty/kors_profiler/LICENSE
# BSL-1.0
# - code from the utf8cpp header-only library
# BSD-2-Clause
# - code from the picojson header-only library
# Unlicense OR MIT
# - code from the stb_vorbis header-only library
License:        %{shrink:
                  GPL-3.0-only WITH Font-exception-2.0
                  AND GPL-2.0-or-later
                  AND (GPL-2.0-only OR GPL-3.0-only)
                  AND GPL-3.0-or-later
                  AND LGPL-3.0-only
                  AND LGPL-2.1-or-later
                  AND MIT
                  AND BSD-2-Clause
                  AND (Unlicense OR MIT)
                }
URL:            https://musescore.org/
VCS:            git:%{giturl}.git

%global fontorg         org.musescore
%global fontdocs        fonts/README.md

%global fontfamily1     MScore
%global fontsummary1    MuseScore base music font
%global fontlicense1    GPL-3.0-or-later WITH Font-exception-2.0
%global fonts1          fonts/mscore/MScore.otf
%global fontconfs1      %{SOURCE1}
%global fontdescription1 %{expand:This package contains the base MuseScore music font.  It is derived from the
Emmentaler font created for Lilypond, but has been modified for MuseScore.}
%global fontpkgheader1  %{expand:
Epoch:          1
Version:        %{mscore_font_ver}
Release:        %{mscore_font_rel}
}

%global fontfamily2     MScoreText
%global fontsummary2    MuseScore base text font
%global fontlicense2    OFL-1.1-RFN
%global fonts2          fonts/mscore/MScoreText.otf
%global fontconfs2      %{SOURCE2}
%global fontdescription2 This package contains the base MuseScore text font.
%global fontpkgheader2  %{expand:
Version:        %{mscoretext_font_ver}
Release:        %{mscoretext_font_rel}
}

%global fontfamily3     MusescoreIcon
%global fontsummary3    MuseScore icon set
%global fontlicense3    GPL-3.0-or-later WITH Font-exception-2.0
%global fonts3          src/framework/ui/data/MusescoreIcon.ttf
%global fontconfs3      %{SOURCE3}
%global fontdescription3 This package contains a set of MuseScore icons.
%global fontpkgheader3  %{expand:
Version:        %{musescoreicon_font_ver}
Release:        %{musescoreicon_font_rel}
}

%global fontfamily4     MScoreBC
%global fontsummary4    Font with Basso Continuo digits and symbols
%global fontlicense4    OFL-1.1-RFN
%global fonts4          fonts/mscore-BC.ttf
%global fontconfs4      %{SOURCE4}
%global fontdescription4 %{expand:This package contains a MuseScore font with Basso Continuo digits and symbols,
matching glyphs in the main MuseScore font.}
%global fontpkgheader4  %{expand:
Version:        %{mscorebc_font_ver}
Release:        %{mscorebc_font_rel}
}

%global fontfamily5     MScoreTabulature
%global fontsummary5    Font with Renaissance-style tabulatures
%global fontlicense5    OFL-1.1-RFN
%global fonts5          fonts/mscoreTab.ttf
%global fontconfs5      %{SOURCE5}
%global fontdescription5 This package contains a MuseScore font with Renaissance-style tabulatures.
%global fontpkgheader5  %{expand:
Version:        %{mscoretabulature_font_ver}
Release:        %{mscoretabulature_font_rel}
}

%global fontfamily6     MuseJazz
%global fontsummary6    Handwritten font for text, chord names, and so forth
%global fontlicense6    OFL-1.1
%global fontlicenses6   fonts/musejazz/OFL.txt
%global fonts6          fonts/musejazz/MuseJazz.otf
%global fontconfs6      %{SOURCE6}
%global fontdescription6 %{expand:This package contains a MuseScore font with a handwritten look for text, chord
names, etc.}
%global fontpkgheader6  %{expand:
Version:        %{musejazz_font_ver}
Release:        %{musejazz_font_rel}
}

%global fontfamily7     MuseJazz Text
%global fontsummary7    Text font to complement MuseJazz
%global fontlicense7    OFL-1.1
%global fontlicenses7   fonts/musejazz/OFL.txt
%global fonts7          fonts/musejazz/MuseJazzText.otf
%global fontconfs7      %{SOURCE7}
%global fontdescription7 The MuseJazz Text font is designed to complement the MuseJazz font.
%global fontpkgheader7  %{expand:
Version:        %{musejazz_font_ver}
Release:        %{musejazz_font_rel}
}

%global fontfamily8     Gootville
%global fontsummary8    Derivative of the Gonville font
%global fontlicense8    OFL-1.1
%global fonts8          fonts/gootville/Gootville.otf
%global fontdocs8       fonts/gootville/readme.txt
%global fontconfs8      %{SOURCE8}
%global fontdescription8 %{expand:Gootville is a derivative of the Gonville font created by Simon Tatham for
Lilypond.  The two fonts have common graphic aspects, but the registration,
glyph order, and other aspects of Gootville have been modified for MuseScore.}
%global fontpkgheader8  %{expand:
Version:        %{gootville_font_ver}
Release:        %{gootville_font_rel}
}

%global fontfamily9     Gootville Text
%global fontsummary9    Text font to complement Gootville
%global fontlicense9    OFL-1.1
%global fonts9          fonts/gootville/GootvilleText.otf
%global fontdocs9       fonts/gootville/readme.txt
%global fontconfs9      %{SOURCE9}
%global fontdescription9 The Gootville Text font is designed to complement the Gootville font.
%global fontpkgheader9  %{expand:
Version:        %{gootville_text_font_ver}
Release:        %{gootville_text_font_rel}
}

Source0:        %{giturl}/archive/v%{musescore_ver}/MuseScore-%{musescore_ver}.tar.gz
# Fontconfig files
Source1:        65-%{fontpkgname1}.conf
Source2:        65-%{fontpkgname2}.conf
Source3:        65-%{fontpkgname3}.conf
Source4:        65-%{fontpkgname4}.conf
Source5:        65-%{fontpkgname5}.conf
Source6:        65-%{fontpkgname6}.conf
Source7:        65-%{fontpkgname7}.conf
Source8:        65-%{fontpkgname8}.conf
Source9:        65-%{fontpkgname9}.conf

# Unbundle fdk-aac, ffmpeg, gtest, liblouis, and stb.
# We cannot unbundle KDDockWidgets because the Fedora package builds the
# QtWidgets version, but MuseScore needs the QtQuick version.
# See https://bugzilla.redhat.com/show_bug.cgi?id=2227098
Patch:          %{name}-unbundle-libs.patch
# Unbundle the fonts to comply with the font packaging guidelines
Patch:          %{name}-unbundle-fonts.patch
# Workaround to avoid an out-of-bounds vector access that causes crashes.
# This patch treats the symptom, not the actual disease.  We need to find
# and fix the underlying cause.
Patch:          %{name}-vector.patch
# Avoid using an uninitialized variable
Patch:          %{name}-uninit.patch
# Do not add unnecessary rpaths
Patch:          %{name}-no-rpath.patch
# Fix build failures due to missing #include directives
Patch:          %{name}-include.patch
# Update fluidsynth from version 2.3.3 to 2.3.7 to fix several bugs
Patch:          %{name}-fluidsynth-2.3.7.patch
# Fix a CVE in the bundled fluidsynth
Patch:          %{name}-CVE-2025-56225.patch
# Enable building with the Fedora VST 3 SDK package
Patch:          %{name}-vst.patch
# Fix a Qt 6.11 problem with StyledDropdown navigation
# https://github.com/musescore/MuseScore/pull/34204
Patch:          %{name}-styleddropdownnavigation.patch
# Fix a CVE in the bundled fluidsynth
Patch:          %{name}-CVE-2026-61714.patch
# Fix build with Qt 6.12
# https://github.com/musescore/muse_framework/pull/256
Patch:          %{name}-fix-build-with-qt-6-12.patch
# Fix MuseSampler refusal to run when invoked as "mscore"
# See https://github.com/NixOS/nixpkgs/issues/318210#issuecomment-2351919536
# and https://bugzilla.redhat.com/show_bug.cgi?id=2404987
Patch:          %{name}-musesampler-init.patch

# See https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}
BuildSystem:    cmake
BuildOption(conf): -DCMAKE_BUILD_TYPE:STRING=RELEASE
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_FLAC:BOOL=ON
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_FREETYPE:BOOL=ON
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_HARFBUZZ:BOOL=ON
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_LAME:BOOL=ON
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_MNXDOM:BOOL=ON
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_OPUS:BOOL=ON
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_OPUSENC:BOOL=ON
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_PUGIXML:BOOL=ON
BuildOption(conf): -DMUE_COMPILE_USE_SYSTEM_UTF8CPP:BOOL=ON
BuildOption(conf): -DMUE_DOWNLOAD_SOUNDFONT:BOOL=OFF
BuildOption(conf): -DMUSE_APP_BUILD_MODE:STRING=release
BuildOption(conf): -DMUSE_COMPILE_USE_PCH:BOOL=OFF
BuildOption(conf): -DMUSE_COMPILE_USE_UNITY:BOOL=OFF
BuildOption(conf): -DMUSE_ENABLE_UNIT_TESTS:BOOL=OFF
BuildOption(conf): -DMUSE_MODULE_AUDIO_PIPEWIRE:BOOL=ON
BuildOption(conf): -DMUSE_MODULE_GLOBAL_LOGGER_DEBUGLEVEL:BOOL=OFF
BuildOption(conf): -DMUSE_MODULE_NETWORK_WEBSOCKET:BOOL=ON
BuildOption(conf): -DMUSE_MODULE_VST:BOOL=ON

BuildRequires:  cmake(Qt6)
BuildRequires:  cmake(Qt6Concurrent)
BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Core5Compat)
BuildRequires:  cmake(Qt6DBus)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6GuiPrivate)
BuildRequires:  cmake(Qt6LinguistTools)
BuildRequires:  cmake(Qt6Network)
BuildRequires:  cmake(Qt6NetworkAuth)
BuildRequires:  cmake(Qt6PrintSupport)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6QuickWidgets)
BuildRequires:  cmake(Qt6ShaderTools)
BuildRequires:  cmake(Qt6StateMachine)
BuildRequires:  cmake(Qt6Svg)
BuildRequires:  cmake(Qt6WebSockets)
BuildRequires:  cmake(Qt6Widgets)
BuildRequires:  cmake(Qt6Xml)
BuildRequires:  desktop-file-utils
BuildRequires:  font(bravura)
BuildRequires:  font(bravuratext)
BuildRequires:  font(campania)
BuildRequires:  font(finalebroadway)
BuildRequires:  font(finalebroadwaytext)
BuildRequires:  font(finalemaestro)
BuildRequires:  font(finalemaestrotext)
BuildRequires:  font(freesans)
BuildRequires:  font(freeserif)
BuildRequires:  font(petaluma)
BuildRequires:  font(petalumascript)
BuildRequires:  font(petalumatext)
BuildRequires:  fontforge
BuildRequires:  fonts-rpm-macros
BuildRequires:  gcc-c++
BuildRequires:  lame-devel
BuildRequires:  libappstream-glib
BuildRequires:  make
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(fdk-aac)
BuildRequires:  pkgconfig(flac)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(liblouis)
BuildRequires:  pkgconfig(libopusenc)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(mnxdom)
BuildRequires:  pkgconfig(opus)
BuildRequires:  pkgconfig(pugixml)
BuildRequires:  qt6-doctools
BuildRequires:  stb_vorbis-static
BuildRequires:  utf8cpp-static
BuildRequires:  vst3sdk-devel

# Test dependencies
#BuildRequires:  mesa-dri-drivers
#BuildRequires:  mutter
#BuildRequires:  qt6-qtwayland
#BuildRequires:  xwayland-run

Requires:       gootville-fonts = %{gootville_font_ver}-%{gootville_font_rel}
Requires:       gootville-text-fonts = %{gootville_text_font_ver}-%{gootville_text_font_rel}
Requires:       mscore-fonts = 1:%{mscore_font_ver}-%{mscore_font_rel}
Requires:       mscorebc-fonts = %{mscorebc_font_ver}-%{mscorebc_font_rel}
Requires:       mscoretabulature-fonts = %{mscoretabulature_font_ver}-%{mscoretabulature_font_rel}
Requires:       mscoretext-fonts = %{mscoretext_font_ver}-%{mscoretext_font_rel}
Requires:       musejazz-fonts = %{musejazz_font_ver}-%{musejazz_font_rel}
Requires:       musejazz-text-fonts = %{musejazz_font_ver}-%{musejazz_font_rel}
Requires:       musescoreicon-fonts = %{musescoreicon_font_ver}-%{musescoreicon_font_rel}
Requires:       %{name}-data = %{musescore_ver}-%{release}
Requires:       %{name}-soundfont = %{soundfont_ver}-%{soundfont_rel}

Requires:       font(bravura)
Requires:       font(bravuratext)
Requires:       font(campania)
Requires:       font(edwin)
Requires:       font(finalebroadway)
Requires:       font(finalebroadwaytext)
Requires:       font(finalemaestro)
Requires:       font(finalemaestrotext)
Requires:       font(freesans)
Requires:       font(freeserif)
Requires:       font(leland)
Requires:       font(lelandtext)
Requires:       font(petaluma)
Requires:       font(petalumascript)
Requires:       font(petalumatext)
Requires:       hicolor-icon-theme
Requires:       liblouis-tables
Requires:       soundfont2
Requires:       soundfont2-default

Recommends:     ((libavcodec-free and libavformat-free and libavutil-free and libswresample-free and libswscale-free) or ffmpeg-libs)

# The following products have been modified from their upstream versions,
# or MuseScore uses internal (non-public) APIs
Provides:       bundled(beatroot-vamp) = 1.0
Provides:       bundled(fluidsynth) = 2.3.7
Provides:       bundled(intervaltree) = 0.1
Provides:       bundled(picojson) = 1.3.0
Provides:       bundled(rtf2html) = 0.2.0
Provides:       bundled(KDDockWidgets) = 1.5.0

# The following products were developed specifically for MuseScore and their
# documentation identifies them as copylibs.
Provides:       bundled(kors_async) = 1.4
Provides:       bundled(kors_logger) = 1.3
Provides:       bundled(kors_modularity) = 1.2
Provides:       bundled(kors_msgpack) = 1.0
Provides:       bundled(kors_profiler) = 1.2
Provides:       bundled(kors_rpcqueue) = 1.0

# It might be possible to unbundle libmei.  However, libmei is unmaintained
# upstream: https://github.com/DDMAL/libmei
Provides:       bundled(libmei) = 3.1.0

%description
MuseScore is a free cross platform WYSIWYG music notation program.  Some
highlights:

    * WYSIWYG, notes are entered on a "virtual note sheet"
    * Unlimited number of staves
    * Up to four voices per staff
    * Easy and fast note entry with mouse, keyboard or MIDI
    * Integrated sequencer and FluidSynth software synthesizer
    * Import and export of MusicXML and Standard MIDI Files (SMF)
    * Translated in 26 languages

%package        data
Summary:        Common data for MuseScore
Version:        %{musescore_ver}
License:        GPL-3.0-only WITH Font-exception-2.0
BuildArch:      noarch

%description    data
Shared data for all MuseScore installations.

%package        soundfont
Summary:        Basic soundfont for MuseScore
Version:        %{soundfont_ver}
Release:        %{soundfont_rel}
License:        MIT
BuildArch:      noarch

%description    soundfont
This is a scaled-down version of MuseScore_General-HQ.sf2 that replaces some
of the larger instruments to save memory and CPU on older PCs.  This SoundFont
is currently a work-in-progress.  Some samples are derived from FluidR3Mono.

%fontpkg -a

%prep
%autosetup -n MuseScore-%{musescore_ver} -p1

# Remove bundled stuff
rm -rf \
   thirdparty/dtl \
   src/braille/thirdparty/liblouis \
   src/framework/audio/thirdparty/{dr_libs,fdk-aac,flac,lame,opus,opusenc,stb} \
   src/framework/draw/thirdparty/freetype \
   src/framework/global/thirdparty/pugixml \
   src/framework/testing/thirdparty/googletest

# Font compatibility symlinks so we can use resource files in place
cd fonts
ln -s edwin %{name}-edwin-fonts
ln -s gootville %{name}-gootville-fonts
ln -s gootville %{name}-gootville-text-fonts
ln -s leland %{name}-leland-fonts
ln -s leland %{name}-leland-text-fonts
ln -s mscore %{name}-fonts
ln -s mscore %{name}-mscoretext-fonts
ln -s musejazz %{name}-musejazz-fonts
ln -s musejazz %{name}-musejazz-text-fonts

mkdir %{name}-mscorebc-fonts
ln -s ../mscore-BC.sfd %{name}-mscorebc-fonts/mscore-BC.sfd
ln -s ../mscore-BC.ttf %{name}-mscorebc-fonts/mscore-BC.ttf

mkdir %{name}-mscoretabulature-fonts
ln -s ../mscoreTab.sfd %{name}-mscoretabulature-fonts/mscoreTab.sfd
ln -s ../mscoreTab.ttf %{name}-mscoretabulature-fonts/mscoreTab.ttf
cd ..

%conf -p
# Build the actual program
export CFLAGS='%{build_cflags} -I%{_includedir}/ffmpeg -I%{_includedir}/freetype2 -I%{_includedir}/harfbuzz -I%{_includedir}/vst3sdk'
export CXXFLAGS='%{build_cxxflags} -I%{_includedir}/ffmpeg -I%{_includedir}/freetype2 -I%{_includedir}/harfbuzz -I%{_includedir}/vst3sdk'
# now binding breaks RTLD_LAZY, used by Muse Sounds
export LDFLAGS='%{build_ldflags} -Wl,-z,lazy'

%build -p
export PREFIX=%{_prefix}
export VERBOSE=1

%build -a
# Build the man pages
PREFIX=%{_prefix} %cmake_build --target manpages

# Build the fonts
%fontbuild -a

%install -p
export PREFIX=%{_prefix}

%install -a
# Upstream's symlink attempt fails
ln -s mscore %{buildroot}%{_bindir}/musescore

# Delete files that we don't want to install
rm -rf %{buildroot}%{_includedir} %{buildroot}%{_libdir}

# Install fonts
%fontinstall -a
mkdir -p %{buildroot}%{_datadir}/mscore-%{musescore_maj}/fonts
cp -p fonts/*.xml %{buildroot}%{_datadir}/mscore-%{musescore_maj}/fonts

# The Fedora font macros generate invalid metainfo; see bz 1943727.
sed -e 's,<!\[CDATA\[\([^]]*\)\]\]>,\1,g' \
  -i %{buildroot}%{_metainfodir}/%{fontorg}.gootville-fonts.metainfo.xml \
  %{buildroot}%{_metainfodir}/%{fontorg}.gootville-text-fonts.metainfo.xml \
  %{buildroot}%{_metainfodir}/%{fontorg}.mscore-fonts.metainfo.xml \
  %{buildroot}%{_metainfodir}/%{fontorg}.mscorebc-fonts.metainfo.xml \
  %{buildroot}%{_metainfodir}/%{fontorg}.mscoretabulature-fonts.metainfo.xml \
  %{buildroot}%{_metainfodir}/%{fontorg}.mscoretext-fonts.metainfo.xml \
  %{buildroot}%{_metainfodir}/%{fontorg}.musejazz-fonts.metainfo.xml \
  %{buildroot}%{_metainfodir}/%{fontorg}.musejazz-text-fonts.metainfo.xml \
  %{buildroot}%{_metainfodir}/%{fontorg}.musescoreicon-fonts.metainfo.xml

# Install SMuFL metadata
mkdir -p %{buildroot}%{_datadir}/SMuFL/Fonts/MScore
cp -p fonts/mscore/metadata.json %{buildroot}%{_datadir}/SMuFL/Fonts/MScore
ln -s metadata.json %{buildroot}%{_datadir}/SMuFL/Fonts/MScore/MScore.json
ln -s MScore %{buildroot}%{_datadir}/SMuFL/Fonts/Emmentaler
mkdir -p %{buildroot}%{_datadir}/SMuFL/Fonts/Gootville
cp -p fonts/gootville/metadata.json \
      %{buildroot}%{_datadir}/SMuFL/Fonts/Gootville
ln -s metadata.json %{buildroot}%{_datadir}/SMuFL/Fonts/Gootville/Gootville.json
ln -s Gootville %{buildroot}%{_datadir}/SMuFL/Fonts/Gonville
mkdir -p %{buildroot}%{_datadir}/SMuFL/Fonts/MuseJazz
cp -p fonts/musejazz/metadata.json %{buildroot}%{_datadir}/SMuFL/Fonts/MuseJazz
ln -s metadata.json %{buildroot}%{_datadir}/SMuFL/Fonts/MuseJazz/MuseJazz.json

# Validate the desktop file
desktop-file-validate %{buildroot}%{_datadir}/applications/org.musescore.MuseScore.desktop

# Validate appdata
appstream-util validate-relax --nonet \
  %{buildroot}%{_metainfodir}/org.musescore.MuseScore.appdata.xml

# There are many doc files spread around the tarball. Let's collect them
mv thirdparty/rtf2html/ChangeLog        ChangeLog.rtf2html
mv thirdparty/rtf2html/COPYING.LESSER   COPYING.LESSER.rtf2html
mv thirdparty/rtf2html/README           README.rtf2html
mv thirdparty/rtf2html/README.mscore    README.mscore.rtf2html
mv thirdparty/rtf2html/README.ru        README.ru.rtf2html
mv share/wallpapers/COPYRIGHT           COPYING.wallpapers

# Put a link to the soundfont from the system soundfont directory
mkdir -p %{buildroot}%{_datadir}/soundfonts
ln -s ../mscore-%{musescore_maj}/sound/MS\ Basic.sf3 \
   %{buildroot}%{_datadir}/soundfonts

# Make a man page link for the musescore name
cat > %{buildroot}%{_mandir}/man1/musescore.1 << EOF
.so man1/mscore.1
EOF

%check
%fontcheck -a

# We would like to do this, but the test suite is designed to work with a dev
# build only.  We build in release mode, which causes spurious test failures.
#%%global __ctest xwfb-run -c mutter -- %%{_bindir}/ctest
#export XDG_RUNTIME_DIR=$(mktemp -d /tmp/runtime-mockbuild-XXXX)
#chmod 0700 $XDG_RUNTIME_DIR
#%%ctest
#rm -fr $XDG_RUNTIME_DIR

%files
%doc README.md
%license LICENSE.txt COPYING.LESSER.rtf2html COPYING.wallpapers
%{_bindir}/mscore
%{_bindir}/musescore
%{_mandir}/man1/mscore.1*
%{_mandir}/man1/musescore.1*
%{_datadir}/icons/hicolor/16x16/apps/mscore.png
%{_datadir}/icons/hicolor/24x24/apps/mscore.png
%{_datadir}/icons/hicolor/32x32/apps/mscore.png
%{_datadir}/icons/hicolor/48x48/apps/mscore.png
%{_datadir}/icons/hicolor/64x64/apps/mscore.png
%{_datadir}/icons/hicolor/96x96/apps/mscore.png
%{_datadir}/icons/hicolor/128x128/apps/mscore.png
%{_datadir}/icons/hicolor/512x512/apps/mscore.png
%{_datadir}/icons/hicolor/512x512/mimetypes/application-x-musescore.png
%{_datadir}/icons/hicolor/512x512/mimetypes/application-x-musescore+xml.png
%{_datadir}/icons/hicolor/scalable/mimetypes/application-x-musescore.svg
%{_datadir}/icons/hicolor/scalable/mimetypes/application-x-musescore+xml.svg
%{_datadir}/applications/org.musescore.MuseScore.desktop
%{_datadir}/mime/packages/%{name}.xml
%{_metainfodir}/org.musescore.MuseScore.appdata.xml

%files data
%license LICENSE.txt
%{_datadir}/liblouis/tables/*
%dir %{_datadir}/mscore-%{musescore_maj}/
%{_datadir}/mscore-%{musescore_maj}/autobotscripts/
%{_datadir}/mscore-%{musescore_maj}/extensions/
%{_datadir}/mscore-%{musescore_maj}/fonts/
%{_datadir}/mscore-%{musescore_maj}/plugins/
%{_datadir}/mscore-%{musescore_maj}/styles/
%{_datadir}/mscore-%{musescore_maj}/templates/
%{_datadir}/mscore-%{musescore_maj}/wallpapers/
%{_datadir}/mscore-%{musescore_maj}/workspaces/
%dir %{_datadir}/mscore-%{musescore_maj}/locale/
%{_datadir}/mscore-%{musescore_maj}/locale/languages.json
%lang(af) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_af.qm
%lang(ar) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ar.qm
%lang(ar_DZ) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ar_DZ.qm
%lang(ar_EG) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ar_EG.qm
%lang(ar_SD) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ar_SD.qm
%lang(ast) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ast.qm
%lang(be) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_be.qm
%lang(bg) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_bg.qm
%lang(br) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_br.qm
%lang(ca) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ca.qm
%lang(ca@valencia) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ca@valencia.qm
%lang(cs) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_cs.qm
%lang(cy) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_cy.qm
%lang(da) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_da.qm
%lang(de) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_de.qm
%lang(el) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_el.qm
%lang(en) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_en.qm
%lang(en_GB) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_en_GB.qm
%lang(en_US) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_en_US.qm
%lang(eo) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_eo.qm
%lang(es) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_es.qm
%lang(et) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_et.qm
%lang(eu) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_eu.qm
%lang(fa) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_fa.qm
%lang(fi) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_fi.qm
%lang(fil) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_fil.qm
%lang(fo) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_fo.qm
%lang(fr) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_fr.qm
%lang(ga) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ga.qm
%lang(gd) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_gd.qm
%lang(gl) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_gl.qm
%lang(he) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_he.qm
%lang(hi_IN) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_hi_IN.qm
%lang(hr) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_hr.qm
%lang(hu) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_hu.qm
%lang(hy) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_hy.qm
%lang(id) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_id.qm
%lang(ig) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ig.qm
%lang(it) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_it.qm
%lang(ja) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ja.qm
%lang(ka) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ka.qm
%lang(kab) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_kab.qm
%lang(ko) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ko.qm
%lang(lt) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_lt.qm
%lang(lv) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_lv.qm
%lang(ml) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ml.qm
%lang(mn_MN) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_mn_MN.qm
%lang(mt) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_mt.qm
%lang(nb) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_nb.qm
%lang(nl) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_nl.qm
%lang(nn) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_nn.qm
%lang(pl) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_pl.qm
%lang(pt) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_pt.qm
%lang(pt_BR) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_pt_BR.qm
%lang(ro) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ro.qm
%lang(ru) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_ru.qm
%lang(scn) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_scn.qm
%lang(sk) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_sk.qm
%lang(sl) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_sl.qm
%lang(sr) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_sr.qm
%lang(sr_RS) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_sr_RS.qm
%lang(sv) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_sv.qm
%lang(sv_SE) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_sv_SE.qm
%lang(th) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_th.qm
%lang(tr) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_tr.qm
%lang(uk) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_uk.qm
%lang(uz@Latn) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_uz@Latn.qm
%lang(vi) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_vi.qm
%lang(zh_CN) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_zh_CN.qm
%lang(zh_HK) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_zh_HK.qm
%lang(zh_TW) %{_datadir}/mscore-%{musescore_maj}/locale/instruments_zh_TW.qm
%lang(af) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_af.qm
%lang(ar) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ar.qm
%lang(ar_DZ) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ar_DZ.qm
%lang(ar_EG) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ar_EG.qm
%lang(ar_SD) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ar_SD.qm
%lang(ast) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ast.qm
%lang(be) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_be.qm
%lang(bg) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_bg.qm
%lang(br) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_br.qm
%lang(ca) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ca.qm
%lang(ca@valencia) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ca@valencia.qm
%lang(cs) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_cs.qm
%lang(cy) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_cy.qm
%lang(da) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_da.qm
%lang(de) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_de.qm
%lang(el) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_el.qm
%lang(en) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_en.qm
%lang(en_GB) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_en_GB.qm
%lang(en_US) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_en_US.qm
%lang(eo) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_eo.qm
%lang(es) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_es.qm
%lang(et) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_et.qm
%lang(eu) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_eu.qm
%lang(fa) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_fa.qm
%lang(fi) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_fi.qm
%lang(fil) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_fil.qm
%lang(fo) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_fo.qm
%lang(fr) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_fr.qm
%lang(ga) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ga.qm
%lang(gd) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_gd.qm
%lang(gl) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_gl.qm
%lang(he) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_he.qm
%lang(hi_IN) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_hi_IN.qm
%lang(hr) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_hr.qm
%lang(hu) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_hu.qm
%lang(hy) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_hy.qm
%lang(id) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_id.qm
%lang(ig) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ig.qm
%lang(it) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_it.qm
%lang(ja) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ja.qm
%lang(ka) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ka.qm
%lang(kab) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_kab.qm
%lang(ko) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ko.qm
%lang(lt) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_lt.qm
%lang(lv) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_lv.qm
%lang(ml) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ml.qm
%lang(mn_MN) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_mn_MN.qm
%lang(mt) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_mt.qm
%lang(nb) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_nb.qm
%lang(nl) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_nl.qm
%lang(nn) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_nn.qm
%lang(pl) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_pl.qm
%lang(pt) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_pt.qm
%lang(pt_BR) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_pt_BR.qm
%lang(ro) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ro.qm
%lang(ru) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_ru.qm
%lang(scn) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_scn.qm
%lang(sk) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_sk.qm
%lang(sl) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_sl.qm
%lang(sr) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_sr.qm
%lang(sr_RS) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_sr_RS.qm
%lang(sv) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_sv.qm
%lang(sv_SE) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_sv_SE.qm
%lang(th) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_th.qm
%lang(tr) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_tr.qm
%lang(uk) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_uk.qm
%lang(uz@Latn) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_uz@Latn.qm
%lang(vi) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_vi.qm
%lang(zh_CN) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_zh_CN.qm
%lang(zh_HK) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_zh_HK.qm
%lang(zh_TW) %{_datadir}/mscore-%{musescore_maj}/locale/musescore_zh_TW.qm

%files soundfont
%doc share/sound/MS?Basic_Readme.md share/sound/MS_Basic_Changelog.md
%license share/sound/MS?Basic_License.md
%{_datadir}/mscore-%{musescore_maj}/sound
%{_datadir}/soundfonts/*.sf3

%fontfiles -z 1
%dir %{_datadir}/SMuFL/
%dir %{_datadir}/SMuFL/Fonts/
%{_datadir}/SMuFL/Fonts/MScore/
%{_datadir}/SMuFL/Fonts/Emmentaler

%fontfiles -z 2

%fontfiles -z 3

%fontfiles -z 4

%fontfiles -z 5

%fontfiles -z 6
%dir %{_datadir}/SMuFL/
%dir %{_datadir}/SMuFL/Fonts/
%{_datadir}/SMuFL/Fonts/MuseJazz/

%fontfiles -z 7

%fontfiles -z 8
%dir %{_datadir}/SMuFL/
%dir %{_datadir}/SMuFL/Fonts/
%{_datadir}/SMuFL/Fonts/Gootville/
%{_datadir}/SMuFL/Fonts/Gonville

%fontfiles -z 9

%changelog
* Thu Dec 03 2026 Jerry James  <loganjerry@gmail.com> - 4.7.8-1
- Version 4.7.8

* Fri Nov 20 2026 Jerry James  <loganjerry@gmail.com> - 4.7.7-2
- Fix MuseSampler refusing to run in some circumstances

* Thu Nov 12 2026 Jerry James  <loganjerry@gmail.com> - 4.7.7-1
- Version 4.7.7

* Mon Oct 26 2026 Jerry James <loganjerry@gmail.com> - 4.7.6-1
- Version 4.7.6
- Fix broken release numbers

* Fri Oct 23 2026 Jan Grulich <jgrulich@redhat.com> - 4.7.5-4
- Rebuild (qt6)

* Sat Sep 19 2026 Jerry James <loganjerry@gmail.com> - 4.7.5-2
- Bump release to stay ahead of F44

* Tue Sep 08 2026 Jerry James <loganjerry@gmail.com> - 4.7.5-1
- Version 4.7.5
- Drop ancient Obsoletes
- Recommend the Ffmpeg libraries

* Mon Sep 07 2026 Dominik Mierzejewski <dominik@greysector.net> - 4.7.4-3
- Backport upstream PR to support FFmpeg 9
- Drop unnecessary BuildRequires on FFmpeg (uses bundled headers)

* Mon Jul 20 2026 Jerry James <loganjerry@gmail.com> - 4.7.4-2
- Add patch to fix StyledDropdown null references

* Tue Jul 07 2026 Jerry James <loganjerry@gmail.com> - 4.7.4-1
- Version 4.7.4

* Thu Jun 11 2026 Jerry James <loganjerry@gmail.com> - 4.7.3-1
- Version 4.7.3
- Drop unneeded BuildRequires: dr_libs, gtest, libsndfile

* Tue May 26 2026 Jerry James  <loganjerry@gmail.com> - 4.7.2-1
- Version 4.7.2
- Use the cmake declarative buildsystem
- Drop upstreamed patches: ffmpeg8, qt6.10, tinyxml2-11
- Give the subpackages individual release numbers

* Thu May 14 2026 Jan Grulich <jgrulich@redhat.com> - 4.6.5-39
- Rebuild (qt6)

* Thu Apr 16 2026 Jan Grulich <jgrulich@redhat.com> - 4.6.5-38
- Rebuild (qt6)

* Wed Mar 04 2026 Benjamin A. Beasley <code@musicinmybrain.net> - 4.6.5-37
- Rebuilt with updated dr_wav to fix CVE-2026-29022

* Wed Feb 11 2026 Jerry James <loganjerry@gmail.com> - 4.6.5-36
- Unbundle VST3

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 4.6.5-35
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Jan 09 2026 Jerry James <loganjerry@gmail.com> - 4.6.5-34
- Patch for CVE-2025-56225

* Thu Dec 18 2025 Jerry James <loganjerry@gmail.com> - 4.6.5-33
- Version 4.6.5

* Thu Dec 04 2025 Jerry James <loganjerry@gmail.com> - 4.6.4-32
- Version 4.6.4

* Wed Nov 12 2025 Adam Williamson <awilliam@redhat.com> - 4.6.3-31
- Rebuild for ffmpeg 8 again

* Tue Nov 11 2025 Jerry James <loganjerry@gmail.com> - 4.6.3-30
- Version 4.6.3
- Enable the VST module
- Fix installation of some of the SMuFL fonts

* Wed Nov 05 2025 Dominik Mierzejewski <dominik@greysector.net> - 4.6.2-29
- Fixed build with FFmpeg 8

* Thu Oct 30 2025 Jan Grulich <jgrulich@redhat.com> - 4.6.2-28
- Rebuild (qt6)

* Fri Oct 10 2025 Jerry James <loganjerry@gmail.com> - 4.6.2-27
- Version 4.6.2
- Rework which license/doc file is installed in which package
- Add %%lang markings to translation files

* Wed Oct 08 2025 Jerry James <loganjerry@gmail.com> - 4.6.1-26
- Version 4.6.1
- Drop upstreamed appdata patch

* Thu Oct 02 2025 Jan Grulich <jgrulich@redhat.com> - 4.6.0-25
- Rebuild (qt6)

* Tue Sep 30 2025 Jerry James <loganjerry@gmail.com> - 4.6.0-24
- Version 4.6.0
- Drop upstreamed patch to fix warning about references to temporaries

* Fri Sep 19 2025 Jerry James <loganjerry@gmail.com> - 4.6.0~beta-23
- Version 4.6.0beta
- Build with Qt6 instead of Qt5
- Build with the bundled tinyxml2, which has a change needed to parse MusicXML
- Unbundle liblouis and pugixml
- Drop upstreamed or irrelevant patches: FFMPEG 7 compatibility, alsa-shutdown,
  fix-qmake-path, kors-profiler-race, localtime, mmpeg, modularity-race,
  null-staff, qeventloop, qpainter, qtcore, qvariantlist, qvariantmap,
  qxmlstreamreader, splashscreen
- Add patch to avoid using an uninitialized variable
- Add patch to avoid adding an unnecessary rpath to the mscore binary
- Add patch to add some missing #include directives
- Add patch to update the bundled tinyxml2 from version 10 to 11
- Add patch to update the bundled fluidsynth from version 2.3.3 to 2.3.7
- Add patch to fix a warning about references to temporaries
- Deduplicate files with fdupes instead of hardlink

* Fri Sep 19 2025 Jerry James <loganjerry@gmail.com> - 4.3.2-22
- Rebuild to fix ABI issues

* Sat Aug 23 2025 Benjamin A. Beasley <code@musicinmybrain.net> - 4.3.2-21
- Rebuilt for tinyxml2 11.0.0

* Tue Aug 12 2025 Benjamin A. Beasley <code@musicinmybrain.net> - 4.3.2-20
- Rebuilt with dr_flac 0.13.0, dr_mp3 0.7.0, and dr_wav 0.14.0

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 4.3.2-19
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue May 27 2025 Jitka Plesnikova <jplesnik@redhat.com> - 4.3.2-18
- Rebuilt for flac 1.5.0

* Fri Jan 17 2025 Fedora Release Engineering <releng@fedoraproject.org> - 4.3.2-17
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Tue Dec 17 2024 Benjamin A. Beasley <code@musicinmybrain.net> - 4.3.2-16
- Rebuild with dr_flac 0.12.43, dr_mp3 0.6.40, and dr_wav 0.13.17

* Mon Nov 11 2024 Dominik Mierzejewski <dominik@greysector.net> - 4.3.2-15
- rebuild for tinyxml2

* Mon Sep 23 2024 Fabio Valentini <decathorpe@gmail.com> - 4.3.2-14
- Rebuild for ffmpeg 7

* Thu Jul 18 2024 Fedora Release Engineering <releng@fedoraproject.org> - 4.3.2-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Sat Jun 15 2024 Jerry James <loganjerry@gmail.com> - 4.3.2-12
- Version 4.3.2

* Fri Jun  7 2024 Jerry James <loganjerry@gmail.com> - 4.3.1-11
- Version 4.3.1

* Tue May  7 2024 Jerry James <loganjerry@gmail.com> - 4.3.0-10
- Version 4.3.0

* Sat May 04 2024 Robert-André Mauchin <zebob.m@gmail.com> - 4.2.1-10
- Add patch for FFMPEG 7 compatibility

* Wed Mar 20 2024 Jerry James <loganjerry@gmail.com> - 4.2.1-9
- Add patch to avoid crash with the undefined behavior sanitizer
- Add patch to avoid data race inside kors_profiler
- Add patch to avoid data race in the modularity code

* Mon Feb  5 2024 Jerry James <loganjerry@gmail.com> - 4.2.1-8
- Version 4.2.1
- Add patch to avoid races in localtime()
- Add patch to avoid out-of-bounds vector accesses
- Disable jack support; it interferes with pulseaudio support

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.0-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 4.2.0-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Dec 20 2023 Jerry James <loganjerry@gmail.com> - 4.2.0-5
- Version 4.2.0
- Drop upstreamed neon patch

* Fri Oct 20 2023 Jerry James <loganjerry@gmail.com> - 4.1.1-4
- Another attempt at fixing font metadata loading (bz 2244606)

* Tue Oct 17 2023 Jerry James <loganjerry@gmail.com> - 4.1.1-3
- Link metadata to SMuFL-compliant names (bz 2244606)
- Fix misspelling of mscoretabulature that breaks font loading

* Thu Aug 31 2023 Jerry James <loganjerry@gmail.com> - 4.1.1-2
- Fix Gootville font config file error

* Wed Aug 30 2023 Jerry James <loganjerry@gmail.com> - 4.1.1-1
- Version 4.1.1
- Rename from mscore to musescore
- Unbundle the Leland and Edwin fonts
- Unbundle gtest, tinyxml2, and utf8cpp
- Install SMuFL files in a standard place
- Move large noarch data into data subpackage
- Hardlink duplicate files

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-14
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Wed Nov 30 2022 Jerry James <loganjerry@gmail.com> - 3.6.2-13
- Fix 100% CPU after restarting sound devices (bz 2055986)
- Fix Aeolus crash at exit
- Do not swizzle license names after SPDX conversion

* Tue Nov 29 2022 Jerry James <loganjerry@gmail.com> - 3.6.2-12
- Convert License tags to SPDX

* Fri Sep 23 2022 Jan Grulich <jgrulich@redhat.com> - 3.6.2-12
- Bring back dependencies on qtquickcontrols

* Fri Sep 23 2022 Jan Grulich <jgrulich@redhat.com> - 3.6.2-11
- Drop hardcoded Qt version requirement

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Mon Jul 18 2022 Jerry James <loganjerry@gmail.com> - 3.6.2-9
- Fix doubled slashes in pathnames

* Thu Jul 14 2022 Jan Grulich <jgrulich@redhat.com> - 3.6.2-9
- Rebuild (qt5)

* Tue May 17 2022 Jan Grulich <jgrulich@redhat.com> - 3.6.2-8
- Rebuild (qt5)

* Tue Mar 08 2022 Jan Grulich <jgrulich@redhat.com> - 3.6.2-7
- Rebuild (qt5)

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 3.6.2-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Mon Jul 19 2021 Jerry James <loganjerry@gmail.com> - 3.6.2-4
- Add -appdata patch and use the upstream appdata file
- Fix Edwin font license (was mistakenly AGPLv3 with exceptions)
- Fix invalid font metainfo generated by the Fedora font macros

* Thu Apr 15 2021 Jerry James <loganjerry@gmail.com> - 3.6.2-4
- Update the soundfont (bz 1949861)

* Tue Mar 23 2021 Audrey Toskin <audrey@tosk.in> - 3.6.2-3
- Patch .desktop file to work around possible bug in Qt/KDE.
  See <https://bugzilla.redhat.com/show_bug.cgi?id=1930759>

* Sat Mar  6 2021 Jerry James <loganjerry@gmail.com> - 3.6.2-2
- Add upstream patch to silence Qt 5.15 deprecation warnings

* Mon Feb  8 2021 Jerry James <loganjerry@gmail.com> - 3.6.2-1
- Version 3.6.2

* Wed Jan 27 2021 Jerry James <loganjerry@gmail.com> - 3.6.1-1
- Version 3.6.1
- Drop upstreamed -qt5-5.15 patch

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 3.6-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Wed Jan 20 2021 Jerry James <loganjerry@gmail.com> - 3.6-1
- Version 3.6.0
- Drop upstreamed -edit-reset and -omr patches
- Add qt5-5.15 patch

* Mon Nov 23 07:54:01 CET 2020 Jan Grulich <jgrulich@redhat.com> - 3.5.2-4
- rebuild (qt5)

* Tue Nov 10 2020 Jerry James <loganjerry@gmail.com> - 3.5.2-3
- Unbundle the Campania font
- Convert font packaging to the latest guidelines
- Add -edit-reset patch to fix broken icon paths

* Mon Nov  2 2020 Jerry James <loganjerry@gmail.com> - 3.5.2-2
- Ensure a release build, not a dev build

* Mon Oct 19 2020 Jerry James <loganjerry@gmail.com> - 3.5.2-1
- Version 3.5.2

* Tue Oct  6 2020 Jerry James <loganjerry@gmail.com> - 3.5.1-1
- Version 3.5.1

* Fri Sep 11 2020 Jan Grulich <jgrulich@redhat.com> - 3.5.0-2
- rebuild (qt5)

* Fri Aug  7 2020 Jerry James <loganjerry@gmail.com> - 3.5.0-1
- Version 3.5.0

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 3.4.2-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Mon Apr 06 2020 Rex Dieter <rdieter@fedoraproject.org> - 3.4.2-4
- rebuild (qt5)

* Sat Apr  4 2020 Jerry James <loganjerry@gmail.com> - 3.4.2-3
- Rebuild for updated Bravura fonts

* Wed Mar 18 2020 Jerry James <loganjerry@gmail.com> - 3.4.2-2
- Desktop file should not claim LilyPond support (bz 1813797)

* Mon Feb 17 2020 Jerry James <loganjerry@gmail.com> - 3.4.2-1
- Version 3.4.2
- Drop the -user-default-soundfont patch; use a symlink instead
- R both qt5-qtquickcontrols and qt5-qtquickcontrols2; both seem to be used
- kQOAuth is no longer used, so drop unbundling

* Wed Jan 29 2020 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.4-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Fri Jan 17 2020 Marek Kasik <mkasik@redhat.com> - 3.3.4-4
- Rebuild for poppler-0.84.0

* Sat Dec 14 2019 Jerry James <loganjerry@gmail.com> - 3.3.4-3
- Require QtQuick.Controls version 2

* Mon Dec 09 2019 Jan Grulich <jgrulich@redhat.com> - 3.3.4-2
- rebuild (qt5)

* Wed Dec  4 2019 Jerry James <loganjerry@gmail.com> - 3.3.4-1
- Version 3.3.4

* Tue Nov 26 2019 Jerry James <loganjerry@gmail.com> - 3.3.3-1
- Version 3.3.3

* Fri Nov 22 2019 Jerry James <loganjerry@gmail.com> - 3.3.2-2
- Fix segfault in the aeolus destructor

* Thu Nov 14 2019 Jerry James <loganjerry@gmail.com> - 3.3.2-1
- Version 3.3.2

* Wed Nov 13 2019 Jerry James <loganjerry@gmail.com> - 3.3.1-1
- Version 3.3.1

* Fri Nov  1 2019 Jerry James <loganjerry@gmail.com> - 3.3.0-1
- Version 3.3.0
- Unbundle the bravura fonts

* Wed Sep 25 2019 Jan Grulich <jgrulich@redhat.com> - 3.2.3-3
- rebuild (qt5)

* Thu Jul 25 2019 Fedora Release Engineering <releng@fedoraproject.org> - 3.2.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Thu Jul 18 2019 Jerry James <loganjerry@gmail.com> - 3.2.3-1
- Version 3.2.3
- Update URLs
- Drop upstreamed patches: -fix-files-for-precompiled-header,
  -fix-desktop-file, -fix-fonts_tablature, -missing-includes
- Unbundle gnu-free-{sans,serif}-fonts, kqoauth, and QtSingleApplication
- Remove "and OFL" from main package License; fonts are in -fonts subpackage
- Remove "and CC-BY" from main package License; applies to -doc subpackage

* Mon Jun 17 2019 Jan Grulich <jgrulich@redhat.com> - 2.2.1-11
- rebuild (qt5)

* Wed Jun 05 2019 Jan Grulich <jgrulich@redhat.com> - 2.2.1-10
- rebuild (qt5)

* Thu Apr 25 2019 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 2.2.1-9
- Fix build (#1702062)

* Mon Mar 04 2019 Rex Dieter <rdieter@fedoraproject.org> - 2.2.1-9
- rebuild (qt5)

* Fri Feb 01 2019 Fedora Release Engineering <releng@fedoraproject.org> - 2.2.1-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Thu Dec 13 2018 Rex Dieter <rdieter@fedoraproject.org> - 2.2.1-7
- rebuild (qt5)

* Fri Sep 21 2018 Jan Grulich <jgrulich@redhat.com> - 2.2.1-6
- rebuild (qt5)

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 2.2.1-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Thu Jun 21 2018 Rex Dieter <rdieter@fedoraproject.org> - 2.2.1-4
- rebuild (qt5)

* Thu May 31 2018 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 2.2.1-3
- Fix missing include for qt >= 5.11 (RHBZ#1584834)

* Sun May 27 2018 Rex Dieter <rdieter@fedoraproject.org> - 2.2.1-2
- rebuild (qt5)

* Wed Apr 04 2018 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 2.2.1-1
- Update to 2.2.1

* Wed Feb 14 2018 Jan Grulich <jgrulich@redhat.com> - 2.1.0-12
- rebuild (qt5)

* Thu Feb 08 2018 Fedora Release Engineering <releng@fedoraproject.org> - 2.1.0-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Fri Jan 05 2018 Igor Gnatenko <ignatenkobrain@fedoraproject.org> - 2.1.0-10
- Remove (hopefully) last dependency on qt4

* Fri Jan 05 2018 Igor Gnatenko <ignatenkobrain@fedoraproject.org> - 2.1.0-9
- Remove obsolete scriptlets

* Mon Jan 01 2018 Rex Dieter <rdieter@fedoraproject.org> - 2.1.0-8
- rebuild (qt5)

* Mon Dec 25 2017 Brendan Jones <brendan.jones.it@gmail.com> - 2.1.0-7
- Link against full template path

* Mon Dec 25 2017 Brendan Jones <brendan.jones.it@gmail.com> - 2.1.0-6
- Correct mscz link

* Mon Nov 27 2017 Rex Dieter <rdieter@fedoraproject.org> - 2.1.0-5
- rebuild (qt5)

* Mon Nov 20 2017 Igor Gnatenko <ignatenkobrain@fedoraproject.org> - 2.1.0-4
- Use proper qtsingleapplication (qt5)

* Sun Oct 29 2017 Brendan Jones <brendan.jones.it@gmail.com> - 2.1.0-3
- Use system libs

* Sat Oct 21 2017 Brendan Jones <brendan.jones.it@gmail.com> - 2.1.0-2
- Remove non-free scores
- Fix pch project depends
- Reorder patches

* Tue Oct 17 2017 Brendan Jones <brendan.jones.it@gmail.com> - 2.1.0-1
- Update to 2.1

* Wed Oct 11 2017 Rex Dieter <rdieter@fedoraproject.org> - 2.0.3-10
- BR: qt5-qtbase-private-devel

* Thu Aug 03 2017 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.3-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Binutils_Mass_Rebuild

* Wed Jul 26 2017 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.3-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Sun Jun 18 2017 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 2.0.3-7
- Removed BR: qt5-qtquick1-devel as it is no longer in Fedora

* Mon May 15 2017 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 2.0.3-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_27_Mass_Rebuild

* Fri Feb 10 2017 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.3-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_Mass_Rebuild

* Sat Nov 19 2016 Peter Robinson <pbrobinson@fedoraproject.org> 2.0.3-4
- Rebuild (Power64)

* Mon May 09 2016 Brendan Jones <brendan.jones.it@gmail.com> 2.0.3-3
- Font locations

* Fri May 06 2016 Brendan Jones <brendan.jones.it@gmail.com> 2.0.3-2
- correct load and font errors

* Sun Apr 24 2016 Brendan Jones <brendan.jones.it@gmail.com> 2.0.3-1
- Update to 2.0.3
- fix make job flags
- rename modified patches

* Sat Feb 27 2016 Brendan Jones <brendan.jones.it@gmail.com> 2.0.2-1
- Update to 2.0.2

* Thu Feb 04 2016 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.1-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_24_Mass_Rebuild

* Thu Nov 19 2015 Brendan Jones <brendan.jones.it@gmail.com> 2.0.1-6
- Fix fonts_tabulature.xml location bug rhbz#1236965 rhbz#1262528

* Wed Sep 16 2015 Marcin Juszkiewicz <mjuszkiewicz@redhat.com> - 2.0.1-5
- added backport fixing compilation with Qt5.5 - rhbz#1263806

* Tue Jul 14 2015 Brendan Jones <brendan.jones.it@gmail.com> 2.0.1-4
- Rebuilt

* Tue Jun 30 2015 Brendan Jones <brendan.jones.it@gmail.com> 2.0.1-3
- Fix font locations

* Tue Jun 23 2015 Brendan Jones <bsjones@fedoraproject.org> - 2.0.1-2
- Clean up change log

* Tue Jun 23 2015 Brendan Jones <bsjones@fedoraproject.org> - 2.0.1-1
- Update to 2.0.1 - patches provided by Bodhi Zazen

* Wed Jun 17 2015 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 2.0.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_23_Mass_Rebuild

* Wed Apr 29 2015 Tom Callaway <spot@fedoraproject.org> - 2.0.0-3
- do not strip bits when installing (bz 1215956)

* Sat Apr 25 2015 Tom Callaway <spot@fedoraproject.org> - 2.0.0-2
- add BR: doxygen
- add -fsigned-char for ARM

* Sat Apr 25 2015 Igor Gnatenko <ignatenkobrain@fedoraproject.org> - 2.0.0-1
- Remove mp3 support to fix FTBFS
- Add pulseaudio-libs-devel to BR

* Tue Nov 18 2014 Parag Nemade <pnemade AT redhat DOT com> - 1.3-8
- Add metainfo file to show mscore-MuseJazz font in gnome-software

* Thu Oct 02 2014 Rex Dieter <rdieter@fedoraproject.org> 1.3-7
- update mime scriptlet

* Sun Aug 17 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.3-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_22_Mass_Rebuild

* Sat Jun 07 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.3-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_Mass_Rebuild

* Wed Feb 26 2014 Dan Horák <dan[at]danny.cz> - 1.3-4
- fix FTBFS (#992300)

* Sat Aug 03 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.3-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_20_Mass_Rebuild

* Fri Apr 12 2013 Tom Callaway <spot@fedoraproject.org> - 1.3-2
- perl(Pod::Usage) needed for font generation

* Fri Apr 12 2013 Tom Callaway <spot@fedoraproject.org> - 1.3-1
- update to 1.3
- remove mscore/demos/prelude.mscx from source tarball (it is non-free, see bz951379)

* Thu Feb 14 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.2-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_19_Mass_Rebuild

* Fri Jul 20 2012 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_18_Mass_Rebuild

* Tue Mar 13 2012 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 1.2-1
- Update to 1.2.

* Sat Mar 03 2012 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 1.1-4
- Fix accidontals crash RHBZ#738044

* Tue Feb 28 2012 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.1-3
- Rebuilt for c++ ABI breakage

* Fri Jan 13 2012 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_17_Mass_Rebuild

* Thu Jul 28 2011 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 1.1-1
- Update to 1.1.

* Tue Feb 08 2011 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 1.0-1
- Update to 1.0.

* Tue Feb 08 2011 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.9.6.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_15_Mass_Rebuild

* Sun Sep 26 2010 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 0.9.6.3-1
- Update to 0.9.6.3

* Thu Aug 19 2010 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 0.9.6.2-1
- Update to 0.9.6.2

* Tue Jul 20 2010 Orcan Ogetbil <oget[DOT]fedora[AT]gmail[DOT]com> - 0.9.6.1-1
- Update to 0.9.6.1

* Mon Jun 14 2010 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.6-1
- Update to 0.9.6
- Split documentation into its own package
- Move some gcc warning fixes into a patch

* Tue Dec 22 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.5-3
- Fix build flags on F-11

* Tue Dec 22 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.5-2
- Add default soundfont support for exported audio files
- Rebuild against new libsndfile for additional functionality
- Drop F-10 related bits from specfile
- Make fonts subpackage noarch
- Fix build failure on arm architecture

* Fri Aug 21 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.5-1
- Update to 0.9.5

* Wed Aug 05 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.4-6
- Update the .desktop file

* Sat Jul 25 2009 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.9.4-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_12_Mass_Rebuild

* Thu Jun 11 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.4-4
- Font package cleanup for F-12 (RHBZ#493463)
- One specfile for all releases

* Mon Mar 23 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.4-3.fc10.1
- Add BR: tetex-font-cm-lgc for Fedora < 11

* Mon Mar 23 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.4-3
- Add Provides: musescore = %%{name}-%%{version}
- Replace "fluid-soundfont" requirement with "soundfont2-default"

* Fri Mar 06 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.4-2
- Add extra BR:tex-cm-lgc for F-11+. This is necessary to build the fonts from source
- Update icon scriptlets according to the new guidelines

* Sat Feb 21 2009 Orcan Ogetbil <oget [DOT] fedora [AT] gmail [DOT] com> 0.9.4-1
- Initial Fedora build
