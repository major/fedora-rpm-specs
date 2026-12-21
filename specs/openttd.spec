# If we have a prerelease version we can define it here
#global prever RC1

Name:           openttd
Version:        16.0
Release:        %autorelease
Summary:        Transport system simulation game

# OpenTTD and its bundled TrueType fonts:       GPL-2.0-only
# src/3rdparty/squirrel, src/3rdparty/md5:      Zlib
# src/3rdparty/fmt, src/3rdparty/nlohmann,
# src/3rdparty/opengl,
# src/3rdparty/openttd_social_integration_api:  MIT
# src/3rdparty/icu (scriptrun):                 Unicode-DFS-2016
# src/3rdparty/monocypher:                      BSD-2-Clause OR CC0-1.0
# Not shipped in any binary package:
#   src/3rdparty/catch2 (BSL-1.0, unit tests only)
#   cmake/3rdparty/llvm (Apache-2.0, build system only)
License:        GPL-2.0-only AND MIT AND Zlib AND Unicode-DFS-2016 AND (BSD-2-Clause OR CC0-1.0)
URL:            https://www.openttd.org
Source0:        https://cdn.openttd.org/openttd-releases/%{version}%{?prever:-%{prever}}/%{name}-%{version}%{?prever:-%{prever}}-source.tar.xz
# AppStream metadata, not provided by upstream
Source1:        org.openttd.OpenTTD.metainfo.xml

BuildRequires:  appstream
BuildRequires:  cmake
BuildRequires:  desktop-file-utils
BuildRequires:  doxygen
BuildRequires:  fluidsynth-devel
BuildRequires:  fontconfig-devel
BuildRequires:  freetype-devel
BuildRequires:  gcc-c++
BuildRequires:  grfcodec
BuildRequires:  harfbuzz-devel
BuildRequires:  libcurl-devel
BuildRequires:  libicu-devel
BuildRequires:  libpng-devel
BuildRequires:  lzo-devel
BuildRequires:  openttd-opengfx
BuildRequires:  opusfile-devel
BuildRequires:  pkgconfig(opengl)
BuildRequires:  SDL2-devel
BuildRequires:  soxr-devel
BuildRequires:  xz-devel
BuildRequires:  zlib-devel

Requires:       hicolor-icon-theme

# src/3rdparty/squirrel is https://github.com/albertodemichelis/squirrel
# But modified for use of OpenTTD
Provides:       bundled(squirrel) = 2.2.5~openttd
# https://github.com/OpenTTD/OpenTTD/issues/11403
Provides:       bundled(fmt) = 11.1.4
Provides:       bundled(nlohmann_json) = 3.11.3
Provides:       bundled(monocypher) = 4.0.2
Provides:       bundled(md5-deutsch)

Recommends:     openttd-opengfx >= 0.5.0
Recommends:     fluid-soundfont-gm

%description
OpenTTD is modeled after a popular transportation business simulation game
by Chris Sawyer and enhances the game experience dramatically. Many features
were inspired by TTDPatch while others are original.


%package docs
Summary:        Developer documentation for OpenTTD
# Doxygen-generated HTML includes jQuery (MIT)
License:        GPL-2.0-only AND MIT
BuildArch:      noarch

%description docs
Developer documentation for OpenTTD. Includes the AI and Game Script API
reference, descriptions of the file formats used by OpenTTD and other
technical notes useful for people making graphics, AI scripts or
translations.


%prep
%autosetup -p1 -n %{name}-%{version}%{?prever:-%{prever}}

# Give the licenses of bundled components unique names for %%license
for f in fmt/LICENSE.rst icu/LICENSE monocypher/LICENCE.md \
         nlohmann/LICENSE.MIT openttd_social_integration_api/LICENSE \
         squirrel/COPYRIGHT; do
    cp -p src/3rdparty/$f LICENSE.$(dirname $f)
done


%build
# Upstream defaults to a Debug build and to Debian-style /usr/games and
# /usr/share/games install paths
%cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_BINDIR=bin \
    -DCMAKE_INSTALL_DATADIR=share
%cmake_build
# HTML reference for the AI and Game Script APIs
%cmake_build --target docs_ai docs_game


%install
%cmake_install

# Shipped via %%license instead
rm %{buildroot}%{_pkgdocdir}/COPYING.md

# The in-game help window looks for these files in the data directory
ln -s ../doc/%{name}/README.md %{buildroot}%{_datadir}/%{name}/README.md
ln -s ../doc/%{name}/changelog.md %{buildroot}%{_datadir}/%{name}/changelog.md
ln -s ../doc/%{name}/known-bugs.md %{buildroot}%{_datadir}/%{name}/known-bugs.md
ln -s ../licenses/%{name}/COPYING.md %{buildroot}%{_datadir}/%{name}/COPYING.md
install -dm 0755 %{buildroot}%{_datadir}/%{name}/docs
ln -s ../../doc/%{name}/docs/fonts.md %{buildroot}%{_datadir}/%{name}/docs/fonts.md

# Developer documentation
install -dm 0755 %{buildroot}%{_docdir}/%{name}-docs
cp -a docs %{buildroot}%{_docdir}/%{name}-docs/
rm %{buildroot}%{_docdir}/%{name}-docs/docs/%{name}.6
cp -a %{__cmake_builddir}/docs/ai-api/html %{buildroot}%{_docdir}/%{name}-docs/ai-api
cp -a %{__cmake_builddir}/docs/gs-api/html %{buildroot}%{_docdir}/%{name}-docs/gs-api

desktop-file-install --dir=%{buildroot}%{_datadir}/applications \
        --add-category=StrategyGame \
        %{buildroot}%{_datadir}/applications/%{name}.desktop

install -Dpm 0644 %{SOURCE1} %{buildroot}%{_metainfodir}/org.openttd.OpenTTD.metainfo.xml


%check
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/org.openttd.OpenTTD.metainfo.xml
%ctest


%files
%license COPYING.md LICENSE.*
%{_pkgdocdir}/
%{_bindir}/%{name}
%{_datadir}/%{name}/
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png
%{_datadir}/pixmaps/%{name}.32.xpm
%{_datadir}/pixmaps/%{name}.64.xpm
%{_mandir}/man6/%{name}.6*
%{_metainfodir}/org.openttd.OpenTTD.metainfo.xml

%files docs
%license COPYING.md
%{_docdir}/%{name}-docs/


%changelog
%autochangelog
